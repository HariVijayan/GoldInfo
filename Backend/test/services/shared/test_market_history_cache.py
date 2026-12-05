from datetime import datetime, timedelta

import pandas as pd
import pytest

from main.core.errors.application_errors import MarketDataUnavailableError
from main.services.shared import market_history_cache as cache


def test_history_is_downloaded_once_and_reused(synthetic_market):
    first = cache.get_aligned_market_history()
    second = cache.get_aligned_market_history()

    assert first is second
    assert len(synthetic_market) == 2  # one gold + one USD/INR download
    assert first.is_stale is False
    assert list(first.aligned_frame.columns) == [
        cache.GOLD_USD_PER_OUNCE_COLUMN, cache.INR_PER_USD_COLUMN, cache.GOLD_INR_PER_GRAM_COLUMN,
    ]
    assert first.aligned_frame.index.is_monotonic_increasing


def test_an_expired_copy_is_downloaded_again(synthetic_market, monkeypatch):
    monkeypatch.setenv("GOLDINFO_MARKET_CACHE_TTL_SECONDS", "60")
    from main.core.config.settings import reset_settings_cache
    reset_settings_cache()
    cache.get_aligned_market_history()
    cache._cached_history = cache.replace(
        cache._cached_history, fetched_at=datetime.now() - timedelta(seconds=120)
    )

    cache.get_aligned_market_history()

    assert len(synthetic_market) == 4


def test_failed_refresh_serves_the_old_copy_flagged_stale(synthetic_market, monkeypatch):
    cache.get_aligned_market_history()
    cache._cached_history = cache.replace(
        cache._cached_history, fetched_at=datetime.now() - timedelta(days=1)
    )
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


def test_clear_forgets_the_copy(synthetic_market):
    cache.get_aligned_market_history()
    cache.clear_market_history_cache()
    cache.get_aligned_market_history()

    assert len(synthetic_market) == 4
