"""
Background upkeep of the saved market data, running while the server runs:

    1. at startup, remove expired copies, then fetch every period that is not
       already saved (the server answers requests meanwhile);
    2. afterwards, once per cleanup interval, remove expired copies.

Cleanup never downloads: the next request that needs a period fetches it.
A plain thread is enough, so there is no scheduler dependency and no operating
system cron entry to set up.
"""

from __future__ import annotations

import logging
import threading

from main.services.shared.market_data_store import (
    get_market_snapshot,
    remove_expired_snapshots,
)

logger = logging.getLogger("app.market_maintenance")

# The periods the app's screens offer. Others the API accepts (5d, ytd) are
# fetched and saved the first time they are asked for.
WARMUP_PERIODS = ("1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "max")

STOP_WAIT_SECONDS = 5.0


class MarketDataMaintenance:
    """The background thread that warms up the saved data at startup and removes expired copies on an interval."""

    def __init__(self, *, warmup_enabled: bool, cleanup_interval_seconds: float):
        """Prepare the thread without starting it."""
        self._warmup_enabled = warmup_enabled
        self._cleanup_interval_seconds = cleanup_interval_seconds
        self._stop_requested = threading.Event()
        self._thread = threading.Thread(
            target=self._run, name="market-data-maintenance", daemon=True
        )

    def start(self) -> None:
        """Start the upkeep."""
        self._thread.start()

    def stop(self) -> None:
        """Ask the thread to stop and wait briefly."""
        self._stop_requested.set()
        self._thread.join(timeout=STOP_WAIT_SECONDS)

    def _cleanup(self) -> None:
        """Remove expired data, logging any failure."""
        try:
            remove_expired_snapshots()
        except Exception:
            logger.exception("Market data cleanup failed")

    def _warm_up(self) -> None:
        """Fetch every offered period that is not already saved."""
        ready_count = 0
        for period in WARMUP_PERIODS:
            if self._stop_requested.is_set():
                return
            try:
                get_market_snapshot(period)
                ready_count += 1
            except Exception as exc:
                # Offline or rate limited: the request that needs it will retry.
                logger.warning("Could not prepare the %s market data: %s", period, exc)
        logger.info("Market data ready for %d of %d periods", ready_count, len(WARMUP_PERIODS))

    def _run(self) -> None:
        """Clean up, warm up, then clean up on each interval."""
        self._cleanup()
        if self._warmup_enabled:
            self._warm_up()
        while not self._stop_requested.wait(self._cleanup_interval_seconds):
            self._cleanup()
