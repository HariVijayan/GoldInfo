import shutil

import pytest

from main.core.config.settings import get_settings
from main.core.errors.application_errors import MarketDataUnavailableError
from main.services.shared import market_history_cache as cache


def test_history_is_downloaded_once_and_reused(synthetic_market):
    first = cache.get_aligned_market_history()
    second = cache.get_aligned_market_history()

    assert len(synthetic_market) == 2  # one gold + one USD/INR download
    assert first.aligned_frame.equals(second.aligned_frame)
    assert first.fetched_at == second.fetched_at
    assert first.is_stale is False
    assert list(first.aligned_frame.columns) == [
        cache.GOLD_USD_PER_OUNCE_COLUMN, cache.INR_PER_USD_COLUMN, cache.GOLD_INR_PER_GRAM_COLUMN,
    ]
    assert first.aligned_frame.index.is_monotonic_increasing


def test_failed_refresh_serves_the_old_copy_flagged_stale(synthetic_market, monkeypatch):
    cache.get_aligned_market_history()
    shutil.rmtree(get_settings().artifacts_directory)
    monkeypatch.setattr(
        "main.services.shared.market_data.yf.download",
        lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline")),
    )

    history = cache.get_aligned_market_history()

    assert history.is_stale is True
    assert len(history.aligned_frame) > 1000


def test_failure_without_any_copy_raises_market_data_unavailable(monkeypatch):
    monkeypatch.setattr(
        "main.services.shared.market_data.yf.download",
        lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline")),
    )

    with pytest.raises(MarketDataUnavailableError) as caught:
        cache.get_aligned_market_history()

    assert caught.value.http_status_code == 502


def test_clear_forgets_the_copy_kept_for_failures(synthetic_market, monkeypatch):
    cache.get_aligned_market_history()
    cache.clear_market_history_cache()
    shutil.rmtree(get_settings().artifacts_directory)
    monkeypatch.setattr(
        "main.services.shared.market_data.yf.download",
        lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline")),
    )

    with pytest.raises(MarketDataUnavailableError):
        cache.get_aligned_market_history()
