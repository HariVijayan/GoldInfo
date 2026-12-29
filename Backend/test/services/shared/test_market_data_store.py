import json
import os
from datetime import datetime, timedelta, timezone

import pytest

from main.core.config.settings import get_settings
from main.services.shared import market_data_store as store


def _period_folder(period="1y"):
    return get_settings().artifacts_directory / period


def _age_saved_copy(period, hours):
    manifest_path = _period_folder(period) / store.MANIFEST_FILE_NAME
    manifest = json.loads(manifest_path.read_text())
    manifest["fetched_at"] = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
    manifest_path.write_text(json.dumps(manifest))


def test_a_download_is_saved_and_reused_exactly(synthetic_market):
    first = store.get_market_snapshot("1y")
    second = store.get_market_snapshot("1y")

    assert len(synthetic_market) == 2
    assert second == first
    assert sorted(path.name for path in _period_folder().iterdir()) == sorted(store.SAVED_FILE_NAMES)


def test_each_period_is_saved_on_its_own(synthetic_market):
    store.get_market_snapshot("1mo")
    store.get_market_snapshot("1y")

    assert len(synthetic_market) == 4


@pytest.mark.parametrize("hours, expected_downloads", [(23, 2), (25, 4), (-1, 4)])
def test_only_a_copy_younger_than_a_day_is_used(synthetic_market, hours, expected_downloads):
    store.get_market_snapshot("1y")
    _age_saved_copy("1y", hours)

    store.get_market_snapshot("1y")

    assert len(synthetic_market) == expected_downloads


@pytest.mark.parametrize("file_name, content", [
    ("usd_inr.csv", "date,inr_per_usd\n2026-01-01,1\n"),  # checksum mismatch
    ("gold_usd_per_ounce.csv", ""),
    ("manifest.json", "not json"),
    ("manifest.json", "[1]"),
])
def test_a_damaged_copy_is_downloaded_again(synthetic_market, file_name, content):
    store.get_market_snapshot("1y")
    (_period_folder() / file_name).write_text(content)

    store.get_market_snapshot("1y")

    assert len(synthetic_market) == 4


@pytest.mark.parametrize("content", [
    b"date,wrong\n2026-01-01,1\n",
    b"date,inr_per_usd\n",
    b"date,inr_per_usd\n2026-01-01,nan\n",
    b"date,inr_per_usd\n2026-01-01,-5\n",
    b"date,inr_per_usd\n2026-01-02,1\n2026-01-01,1\n",
    b"date,inr_per_usd\nnot-a-date,1\n",
    b"date,inr_per_usd\n2026-01-01,1,2\n",
])
def test_saved_rows_are_validated_strictly(content):
    with pytest.raises(ValueError):
        store._parse_observations(content, "inr_per_usd")


@pytest.mark.parametrize("period", ["../secrets", "1y/..", "", "/etc", "1Y"])
def test_only_known_periods_become_paths(synthetic_market, period):
    with pytest.raises(ValueError):
        store.get_market_snapshot(period)

    assert synthetic_market == []


@pytest.mark.skipif(os.name == "nt", reason="creating links needs extra rights on Windows")
def test_links_are_never_followed(synthetic_market, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    victim = outside / "usd_inr.csv"
    victim.write_text("keep me")
    get_settings().artifacts_directory.mkdir(parents=True)
    _period_folder().symlink_to(outside, target_is_directory=True)

    store.get_market_snapshot("1y")
    store.remove_expired_snapshots()

    assert victim.read_text() == "keep me"
    assert [path.name for path in outside.iterdir()] == ["usd_inr.csv"]


def test_a_failed_save_still_returns_the_data(synthetic_market):
    get_settings().artifacts_directory.write_text("a file where the folder should be")

    assert store.get_market_snapshot("1y").gold_history["observations"]


@pytest.mark.parametrize("failing_ticker, instrument", [
    ("GC=F", store.INSTRUMENT_GOLD), ("INR=X", store.INSTRUMENT_USD_INR),
])
def test_a_failed_download_names_the_series_and_saves_nothing(
    synthetic_market, monkeypatch, failing_ticker, instrument
):
    from main.services.shared import market_data

    working_download = market_data.yf.download

    def download(ticker, **arguments):
        if ticker == failing_ticker:
            raise RuntimeError("offline")
        return working_download(ticker, **arguments)

    monkeypatch.setattr(market_data.yf, "download", download)

    with pytest.raises(store.InstrumentDownloadError) as caught:
        store.get_market_snapshot("1y")

    assert caught.value.instrument == instrument
    assert not _period_folder().exists()


def test_cleanup_removes_expired_copies_only(synthetic_market):
    store.get_market_snapshot("1mo")
    store.get_market_snapshot("1y")
    _age_saved_copy("1mo", 25)

    assert store.remove_expired_snapshots() == ["1mo"]

    assert not _period_folder("1mo").exists()
    assert _period_folder("1y").is_dir()
    assert len(synthetic_market) == 4  # cleanup never downloads


def test_cleanup_leaves_files_it_did_not_write(synthetic_market):
    store.get_market_snapshot("1y")
    _age_saved_copy("1y", 25)
    (_period_folder() / "notes.txt").write_text("mine")
    (_period_folder() / f"{store.TEMPORARY_FILE_PREFIX}abc").write_text("half written")

    store.remove_expired_snapshots()

    assert [path.name for path in _period_folder().iterdir()] == ["notes.txt"]
