"""
The full aligned gold and USD/INR history as a data frame, for the savings tabs.

The data comes from the saved market snapshots (market_data_store), which
decide whether a download is needed. The last good frame is also kept in
memory: if a refresh fails, it is returned and flagged as stale so the caller
can tell the user. Without any copy the failure is raised as
MarketDataUnavailableError.
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, replace
from datetime import datetime

import pandas as pd

from main.core.errors.application_errors import MarketDataUnavailableError
from main.services.shared.conversion import TROY_OUNCE_GRAMS, convert_gold_history
from main.services.shared.market_data_store import get_market_snapshot

logger = logging.getLogger("app.market_cache")

HISTORY_PERIOD = "max"

GOLD_USD_PER_OUNCE_COLUMN = "gold_usd_per_ounce"
INR_PER_USD_COLUMN = "inr_per_usd"
GOLD_INR_PER_GRAM_COLUMN = "gold_inr_per_gram"


@dataclass(frozen=True)
class AlignedMarketHistory:
    """
    Aligned daily history indexed by date (ascending, unique).

    Treat the frame as read-only: callers must copy before changing it.
    """

    aligned_frame: pd.DataFrame
    fetched_at: datetime
    is_stale: bool


_cache_lock = threading.Lock()
_cached_history: AlignedMarketHistory | None = None


def _load_aligned_history() -> tuple[pd.DataFrame, datetime]:
    """The aligned frame and when its data was fetched (local time)."""

    snapshot = get_market_snapshot(HISTORY_PERIOD)

    converted_data = convert_gold_history(
        gold_history=snapshot.gold_history,
        usd_inr_history=snapshot.usd_inr_history,
        requested_period=HISTORY_PERIOD,
    )

    aligned_frame = pd.DataFrame(converted_data["gold_inr_per_ounce"])
    aligned_frame["date"] = pd.to_datetime(aligned_frame["date"])
    aligned_frame = aligned_frame.set_index("date").sort_index()
    aligned_frame[GOLD_INR_PER_GRAM_COLUMN] = (
        aligned_frame["gold_inr_per_ounce"] / TROY_OUNCE_GRAMS
    )

    selected_frame = aligned_frame[
        [
            GOLD_USD_PER_OUNCE_COLUMN,
            INR_PER_USD_COLUMN,
            GOLD_INR_PER_GRAM_COLUMN,
        ]
    ]
    return selected_frame, snapshot.fetched_at.astimezone().replace(tzinfo=None)


def clear_market_history_cache() -> None:
    """Forget the saved copy. Used by tests."""

    global _cached_history
    with _cache_lock:
        _cached_history = None


def get_aligned_market_history() -> AlignedMarketHistory:
    """The full aligned history, or the last good copy if a refresh fails."""
    global _cached_history

    with _cache_lock:
        try:
            aligned_frame, fetched_at = _load_aligned_history()
        except (RuntimeError, ValueError) as exc:
            if _cached_history is not None:
                logger.warning(
                    "Refresh failed, serving the cached copy from %s: %s",
                    _cached_history.fetched_at.isoformat(timespec="seconds"),
                    exc,
                )
                _cached_history = replace(_cached_history, is_stale=True)
                return _cached_history

            raise MarketDataUnavailableError(
                f"Market data retrieval failed: {exc}"
            ) from exc

        _cached_history = AlignedMarketHistory(
            aligned_frame=aligned_frame,
            fetched_at=fetched_at,
            is_stale=False,
        )
        return _cached_history
