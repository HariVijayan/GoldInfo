from datetime import date

import pytest

from main.core.errors.application_errors import InputValidationError
from main.services.trend.trend_news import NewsArticle, NewsFeedError
from main.services.trend.trend_service import run_trend_analysis

FETCH = "main.services.trend.trend_service.fetch_news_articles"


def test_each_direction_is_limited_and_articles_run_by_date(synthetic_market, install_pipeline, monkeypatch):
    install_pipeline(reply="[ORIGINAL]\nGold moved.")
    monkeypatch.setattr(FETCH, lambda direction, *arguments: [
        NewsArticle(f"Gold prices {word} as war fears grip markets", f"https://news.google.com/{day}", "Mint", day)
        for word, day in (("surge" if direction == "spike" else "slump", "2025-06-13"),
                          ("rally" if direction == "spike" else "fall", "2025-06-11"))])

    result = run_trend_analysis("5y", limit=2)

    assert len(result["spikes"]) == 2 and len(result["falls"]) == 2
    assert [a["published_date"] for a in result["spikes"][0]["articles"]] == ["2025-06-11", "2025-06-13"]
    assert {f["filename"] for f in result["metadata"]["files"]} == {
        "trend_spikes.csv", "trend_falls.csv", "trend_spike_articles.csv", "trend_fall_articles.csv"}


def test_earliest_and_latest_selection_and_a_date_range(synthetic_market, monkeypatch):
    monkeypatch.setattr(FETCH, lambda *arguments: [])
    dates = {"start_date": date(2020, 1, 1), "end_date": date(2022, 12, 31), "ai_overview_enabled": False}

    early = run_trend_analysis(selection="earliest", limit=1, **dates)
    late = run_trend_analysis(selection="latest", limit=1, **dates)

    assert early["spikes"][0]["inference_date"] < late["spikes"][0]["inference_date"]
    assert early["data_start"] >= "2020-01-01" and late["data_end"] <= "2022-12-31"


def test_a_news_outage_still_returns_the_trends(synthetic_market, monkeypatch):
    def unreachable(*arguments):
        raise NewsFeedError("down")

    monkeypatch.setattr(FETCH, unreachable)

    result = run_trend_analysis("1y", ai_overview_enabled=False)

    assert {p["news_status"] for p in result["spikes"] + result["falls"]} == {"unavailable"}


@pytest.mark.parametrize("arguments", [
    {"period": "1y", "spike_threshold_pct": 0.4},
    {"period": "1y", "fall_threshold_pct": 51},
    {"period": "1y", "limit": 26},
    {"period": "1y", "start_date": date(2020, 1, 1)},
    {"start_date": date(2021, 1, 1), "end_date": date(2020, 1, 1)},
])
def test_bad_options_are_refused(arguments):
    with pytest.raises(InputValidationError):
        run_trend_analysis(**arguments)
