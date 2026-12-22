import pytest

from main.core.errors.application_errors import InputValidationError
from main.services.trend.trend_news import NewsArticle, NewsFeedError
from main.services.trend.trend_service import run_trend_analysis

FETCH = "main.services.trend.trend_service.fetch_news_articles"


def test_periods_come_newest_first_with_scored_articles(synthetic_market, install_pipeline, monkeypatch):
    install_pipeline(reply="[ORIGINAL]\nGold moved.")
    monkeypatch.setattr(FETCH, lambda *arguments: [NewsArticle(
        "Gold prices surge as war fears grip markets", "https://news.google.com/a", "Mint", "2025-06-13")])

    result = run_trend_analysis("1y")

    dates = [p["inference_date"] for p in result["periods"]]
    assert dates == sorted(dates, reverse=True) and dates
    assert result["request"]["threshold_pct"] == 3 and len(dates) <= 12
    assert any(p["articles"] for p in result["periods"])
    assert result["ai_overview"]["views"]["retail"] == result["ai_overview"]["views"]["original"]


def test_a_news_outage_still_returns_the_trends(synthetic_market, monkeypatch):
    def unreachable(*arguments):
        raise NewsFeedError("down")

    monkeypatch.setattr(FETCH, unreachable)

    result = run_trend_analysis("1y", ai_overview_enabled=False)

    assert {p["news_status"] for p in result["periods"]} == {"unavailable"}


def test_a_threshold_outside_the_limits_is_refused():
    with pytest.raises(InputValidationError):
        run_trend_analysis("1y", threshold_pct=40)
