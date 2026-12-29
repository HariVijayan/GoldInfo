import time

from main.core.config.settings import get_settings
from main.services.shared import market_data_maintenance as maintenance


def _wait_until(condition, timeout_seconds=30.0):
    deadline = time.monotonic() + timeout_seconds
    while not condition():
        assert time.monotonic() < deadline, "timed out"
        time.sleep(0.01)


def test_startup_saves_every_period_the_screens_offer(synthetic_market):
    task = maintenance.MarketDataMaintenance(warmup_enabled=True, cleanup_interval_seconds=60)
    task.start()
    folder = get_settings().artifacts_directory
    _wait_until(lambda: (folder / "max" / "manifest.json").is_file())
    task.stop()

    assert sorted(path.name for path in folder.iterdir()) == sorted(maintenance.WARMUP_PERIODS)
    assert len(synthetic_market) == 2 * len(maintenance.WARMUP_PERIODS)


def test_cleanup_repeats_on_the_interval_and_stops_promptly(monkeypatch):
    runs = []
    monkeypatch.setattr(maintenance, "remove_expired_snapshots", lambda: runs.append(1))
    task = maintenance.MarketDataMaintenance(warmup_enabled=False, cleanup_interval_seconds=0.01)

    task.start()
    _wait_until(lambda: len(runs) >= 3)
    task.stop()

    assert not task._thread.is_alive()


def test_one_failing_period_does_not_stop_the_others(monkeypatch):
    asked = []

    def fetch(period):
        asked.append(period)
        raise RuntimeError("offline")

    monkeypatch.setattr(maintenance, "get_market_snapshot", fetch)

    maintenance.MarketDataMaintenance(warmup_enabled=True, cleanup_interval_seconds=60)._warm_up()

    assert asked == list(maintenance.WARMUP_PERIODS)
