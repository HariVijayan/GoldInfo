"""
Saved copies of the market datasets, so repeated requests skip Yahoo Finance.

One folder per history period under the artifacts directory:

    artifacts/1y/gold_usd_per_ounce.csv    read back for calculations
    artifacts/1y/usd_inr.csv               read back for calculations
    artifacts/1y/gold_usd_per_gram.csv     derived, kept for inspection
    artifacts/1y/gold_inr_per_ounce.csv    derived, kept for inspection
    artifacts/1y/gold_inr_per_gram.csv     derived, kept for inspection
    artifacts/1y/manifest.json             when fetched, and a checksum per file

Only market data is saved. Nothing that depends on a user's input (retail
charge, dates, amounts, model) ever reaches this module.

A saved copy is used while it is younger than the configured maximum age.
Anything missing, expired, damaged or unexpected counts as "not saved" and is
downloaded again. A failure to save never fails the request.

Safety rules:
    * folder names come only from SUPPORTED_HISTORY_PERIODS and file names
      only from the constants here, so no request value becomes part of a path;
    * symbolic links are never read, written through or deleted through;
    * files are written to a temporary name and then renamed, the manifest
      last, and every file is checked against the manifest when read;
    * cleanup removes only the files this module writes.

The checksums catch damaged and half-written files. They do not protect
against someone who already has write access to the artifacts folder.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import logging
import math
import os
import threading
import uuid
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from main.core.config.settings import get_settings
from main.services.shared.artifact_files import (
    FILENAME_GOLD_USD_PER_OUNCE,
    FILENAME_USD_INR,
    ArtifactFile,
    build_gold_inr_per_gram_artifact,
    build_gold_inr_per_ounce_artifact,
    build_gold_usd_per_gram_artifact,
    build_gold_usd_per_ounce_artifact,
    build_usd_inr_artifact,
)
from main.services.shared.conversion import convert_gold_history
from main.services.shared.market_data import (
    GOLD_TICKER,
    SOURCE,
    SUPPORTED_HISTORY_PERIODS,
    USD_INR_TICKER,
    GoldHistory,
    MarketObservation,
    UsdInrHistory,
    get_gold_history,
    get_usd_inr_history,
)

logger = logging.getLogger("app.market_store")

INSTRUMENT_GOLD = "gold"
INSTRUMENT_USD_INR = "usd_inr"

MANIFEST_FILE_NAME = "manifest.json"
MANIFEST_VERSION = 1
MAXIMUM_SAVED_FILE_BYTES = 10 * 1024 * 1024
TEMPORARY_FILE_PREFIX = ".tmp-"

# Every file a period folder may hold. The manifest is first so that cleanup
# removes it first: a half-removed folder is then never taken as complete.
SAVED_FILE_NAMES = (
    MANIFEST_FILE_NAME,
    FILENAME_GOLD_USD_PER_OUNCE,
    "gold_usd_per_gram.csv",
    FILENAME_USD_INR,
    "gold_inr_per_ounce.csv",
    "gold_inr_per_gram.csv",
)


class InstrumentDownloadError(RuntimeError):
    """
    A download failed; says which of the two series it was, and hands over the
    gold history if that part had already arrived.
    """

    def __init__(self, instrument: str, message: str, gold_history: GoldHistory | None = None):
        """Keep which series failed and any gold history already fetched."""
        super().__init__(message)
        self.instrument = instrument
        self.gold_history = gold_history


@dataclass(frozen=True)
class MarketSnapshot:
    """Both series of one period and when they were fetched."""

    gold_history: GoldHistory
    usd_inr_history: UsdInrHistory
    fetched_at: datetime  # timezone-aware, UTC


# One lock per period, so two requests never download the same data twice and
# cleanup never removes a folder while it is being read or written. The keys
# are fixed, so requests cannot grow this dictionary.
_period_locks = {period: threading.Lock() for period in SUPPORTED_HISTORY_PERIODS}


def _current_time() -> datetime:
    """The time now, in UTC."""
    return datetime.now(timezone.utc)


def _is_fresh(fetched_at: datetime) -> bool:
    """Whether data this old may still be used."""
    age = _current_time() - fetched_at
    maximum_age = timedelta(seconds=get_settings().market_artifact_max_age_seconds)
    # A time in the future (a changed clock, an edited file) is not trusted.
    return timedelta(0) <= age < maximum_age


def _period_directory(period: str) -> Path:
    """The folder of a known period; refuses any other name."""
    if period not in _period_locks:
        raise ValueError(f"Unsupported history period: {period!r}")
    return get_settings().artifacts_directory / period


# ---------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------


def _read_saved_file(path: Path) -> bytes:
    """Read a regular file of reasonable size."""
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path.name} is missing or is not a regular file")
    with path.open("rb") as saved_file:
        content = saved_file.read(MAXIMUM_SAVED_FILE_BYTES + 1)
    if len(content) > MAXIMUM_SAVED_FILE_BYTES:
        raise ValueError(f"{path.name} is larger than expected")
    return content


def _read_manifest(directory: Path) -> tuple[datetime, dict[str, str]]:
    """The fetch time and the file checksums, or ValueError."""

    manifest = json.loads(_read_saved_file(directory / MANIFEST_FILE_NAME).decode("utf-8"))
    if not isinstance(manifest, dict) or manifest.get("version") != MANIFEST_VERSION:
        raise ValueError("unknown manifest format")
    if manifest.get("period") != directory.name:
        raise ValueError("the manifest belongs to another period")
    checksums = manifest.get("sha256")
    fetched_at = datetime.fromisoformat(str(manifest.get("fetched_at")))
    if fetched_at.tzinfo is None or not isinstance(checksums, dict):
        raise ValueError("incomplete manifest")
    return fetched_at, checksums


def _parse_observations(content: bytes, value_column: str) -> list[MarketObservation]:
    """Strictly parse a saved source CSV; raises ValueError on anything odd."""

    reader = csv.reader(io.StringIO(content.decode("utf-8"), newline=""))
    if next(reader, None) != ["date", value_column]:
        raise ValueError(f"unexpected columns for {value_column}")

    observations: list[MarketObservation] = []
    previous_date = ""
    for row in reader:
        if len(row) != 2:
            raise ValueError("unexpected number of columns")
        observation_date = date.fromisoformat(row[0]).isoformat()
        close = float(row[1])
        if observation_date <= previous_date or not (math.isfinite(close) and close > 0):
            raise ValueError(f"invalid observation on {observation_date}")
        observations.append({"date": observation_date, "close": close})
        previous_date = observation_date

    if not observations:
        raise ValueError(f"no observations for {value_column}")
    return observations


def _build_history(ticker: str, observations: list[MarketObservation]) -> dict:
    """Rebuild a history from saved observations."""
    return {
        "ticker": ticker,
        "source": SOURCE,
        "observations": observations,
        "latest_observation_date": observations[-1]["date"],
    }


def _load_snapshot(period: str) -> MarketSnapshot | None:
    """The saved copy of a period, or None if it cannot be trusted."""
    directory = _period_directory(period)
    if directory.is_symlink() or not directory.is_dir():
        return None

    try:
        fetched_at, checksums = _read_manifest(directory)
        if not _is_fresh(fetched_at):
            return None

        sources: dict[str, bytes] = {}
        for file_name in (FILENAME_GOLD_USD_PER_OUNCE, FILENAME_USD_INR):
            content = _read_saved_file(directory / file_name)
            if hashlib.sha256(content).hexdigest() != checksums.get(file_name):
                raise ValueError(f"{file_name} does not match its checksum")
            sources[file_name] = content

        gold = _parse_observations(sources[FILENAME_GOLD_USD_PER_OUNCE], "gold_usd_per_ounce")
        usd_inr = _parse_observations(sources[FILENAME_USD_INR], "inr_per_usd")
    except (OSError, ValueError, csv.Error, RecursionError) as exc:
        logger.warning("Ignoring the saved %s data: %s", period, exc)
        return None

    return MarketSnapshot(
        gold_history=_build_history(GOLD_TICKER, gold),
        usd_inr_history=_build_history(USD_INR_TICKER, usd_inr),
        fetched_at=fetched_at,
    )


# ---------------------------------------------------------------------------
# Writing
# ---------------------------------------------------------------------------


def _write_atomically(path: Path, content: bytes) -> None:
    """Write through a temporary file so readers never see half a file."""
    temporary_path = path.with_name(f"{TEMPORARY_FILE_PREFIX}{uuid.uuid4().hex}")
    # O_EXCL: never open something that already exists, including a link.
    descriptor = os.open(temporary_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as temporary_file:
            temporary_file.write(content)
        # Replaces a link itself, never the file it points to.
        os.replace(temporary_path, path)
    finally:
        temporary_path.unlink(missing_ok=True)


def _build_saved_artifacts(period: str, snapshot: MarketSnapshot) -> list[ArtifactFile]:
    """The five CSV files saved for a period."""
    converted_data = convert_gold_history(
        snapshot.gold_history, snapshot.usd_inr_history, requested_period=period
    )
    return [
        build_gold_usd_per_ounce_artifact(snapshot.gold_history),
        build_gold_usd_per_gram_artifact(snapshot.gold_history),
        build_usd_inr_artifact(snapshot.usd_inr_history),
        build_gold_inr_per_ounce_artifact(converted_data),
        build_gold_inr_per_gram_artifact(converted_data),
    ]


def _save_snapshot(period: str, snapshot: MarketSnapshot) -> None:
    """Best effort: a problem is logged and the downloaded data is still used."""

    directory = _period_directory(period)
    try:
        artifacts = _build_saved_artifacts(period, snapshot)
        contents = {item["filename"]: item["content"].encode("utf-8") for item in artifacts}
        # Never save data that would be refused when read back.
        _parse_observations(contents[FILENAME_GOLD_USD_PER_OUNCE], "gold_usd_per_ounce")
        _parse_observations(contents[FILENAME_USD_INR], "inr_per_usd")

        if directory.is_symlink():
            raise OSError(f"{directory} is a symbolic link")
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)

        # Remove the old manifest first, so a partial write is never trusted.
        (directory / MANIFEST_FILE_NAME).unlink(missing_ok=True)
        for file_name, content in contents.items():
            _write_atomically(directory / file_name, content)
        manifest = {
            "version": MANIFEST_VERSION,
            "period": period,
            "fetched_at": snapshot.fetched_at.isoformat(),
            "sha256": {
                name: hashlib.sha256(content).hexdigest() for name, content in contents.items()
            },
        }
        _write_atomically(
            directory / MANIFEST_FILE_NAME, json.dumps(manifest, indent=2).encode("utf-8")
        )
    except (OSError, ValueError, RuntimeError) as exc:
        logger.warning("Could not save the %s market data: %s", period, exc)
        return

    logger.info("Saved the %s market data to %s", period, directory)


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------


def _download_snapshot(period: str) -> MarketSnapshot:
    """Fetch both series for a period."""
    fetched_at = _current_time()
    try:
        gold_history = get_gold_history(period=period)
    except RuntimeError as exc:
        raise InstrumentDownloadError(INSTRUMENT_GOLD, str(exc)) from exc
    try:
        usd_inr_history = get_usd_inr_history(period=period)
    except RuntimeError as exc:
        raise InstrumentDownloadError(INSTRUMENT_USD_INR, str(exc), gold_history) from exc
    return MarketSnapshot(gold_history, usd_inr_history, fetched_at)


def get_market_snapshot(period: str) -> MarketSnapshot:
    """
    Gold and USD/INR history for one period: the saved copy when it is fresh,
    else downloaded now and saved. Raises InstrumentDownloadError.
    """

    _period_directory(period)  # refuses an unknown period before locking
    with _period_locks[period]:
        snapshot = _load_snapshot(period)
        if snapshot is not None:
            logger.info(
                "Using the saved %s market data from %s",
                period,
                snapshot.fetched_at.isoformat(timespec="seconds"),
            )
            return snapshot

        snapshot = _download_snapshot(period)
        _save_snapshot(period, snapshot)
        return snapshot


def _is_expired_on_disk(directory: Path) -> bool:
    """Whether a period folder holds nothing that could be served."""
    try:
        fetched_at, _ = _read_manifest(directory)
    except (OSError, ValueError, RecursionError):
        return True  # no usable manifest: nothing here can be served
    return not _is_fresh(fetched_at)


def _remove_file(path: Path) -> bool:
    """Delete one file, reporting whether it was removed."""
    try:
        path.unlink()
    except FileNotFoundError:
        return False
    except OSError as exc:
        logger.warning("Could not remove %s: %s", path, exc)
        return False
    return True


def remove_expired_snapshots() -> list[str]:
    """Delete expired or unusable saved data. Returns the periods cleared."""

    cleared_periods: list[str] = []
    for period in SUPPORTED_HISTORY_PERIODS:
        directory = _period_directory(period)
        with _period_locks[period]:
            if directory.is_symlink() or not directory.is_dir():
                continue
            if not _is_expired_on_disk(directory):
                continue
            removed_count = sum(_remove_file(directory / name) for name in SAVED_FILE_NAMES)
            # Left behind only if the process stopped in the middle of a write.
            for leftover in directory.glob(f"{TEMPORARY_FILE_PREFIX}*"):
                _remove_file(leftover)
            try:
                directory.rmdir()  # only succeeds when nothing else is in it
            except OSError:
                pass
            if removed_count:
                cleared_periods.append(period)

    if cleared_periods:
        logger.info("Removed expired market data: %s", ", ".join(cleared_periods))
    return cleared_periods
