from main.services.trend.trend_overview import build_trend_overview_facts, build_trend_overview_subject


def test_only_the_top_headline_of_each_period_reaches_the_prompt():
    period = {"direction": "spike", "trend_start_date": "2025-06-09", "inference_date": "2025-06-13",
              "trend_sessions": 4, "move_pct": 4.5, "articles": [{"title": "Best story"}, {"title": "Second"}]}

    prompt = build_trend_overview_subject(build_trend_overview_facts([period], "1y", 3)).statistics_prompt

    assert "Best story" in prompt and "Second" not in prompt and "+4.50%" in prompt
