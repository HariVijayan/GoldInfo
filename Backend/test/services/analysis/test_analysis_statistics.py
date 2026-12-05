from datetime import date

import pytest

from main.services.analysis.analysis_statistics import (
    analyze_gold_history,
    find_reference_observation,
    percentage_change,
)


def _rows(*pairs):
    return [{"date": day, "gold_inr_per_ounce": price * 31.1, "gold_inr_per_gram": price} for day, price in pairs]


ROWS = _rows(
    ("2026-01-01", 100.0), ("2026-01-10", 120.0), ("2026-01-20", 80.0), ("2026-02-05", 110.0), ("2026-02-12", 100.0)
)


def test_percentage_change_handles_a_zero_base():
    assert percentage_change(110, 100) == pytest.approx(10.0)
    assert percentage_change(5, 0) is None


def test_reference_is_the_latest_observation_on_or_before_the_target():
    assert find_reference_observation(ROWS, date(2026, 1, 15))["date"] == "2026-01-10"
    assert find_reference_observation(ROWS, date(2025, 12, 1)) is None
    assert find_reference_observation(ROWS, date(2030, 1, 1))["date"] == "2026-02-12"


def test_statistics_of_a_small_series_are_exact():
    analysis = analyze_gold_history(ROWS)

    assert analysis["unit"] == "INR/gram"
    assert analysis["latest_price"] == 100.0 and analysis["previous_price"] == 110.0
    assert analysis["one_session_change_pct"] == pytest.approx(-100 / 11)
    assert analysis["historical_high"] == 120.0 and analysis["historical_high_date"] == "2026-01-10"
    assert analysis["historical_low"] == 80.0 and analysis["historical_low_date"] == "2026-01-20"
    assert analysis["range_position_pct"] == pytest.approx(50.0)
    assert analysis["distance_below_high_pct"] == pytest.approx(100 / 6)
    assert analysis["seven_day_reference_date"] == "2026-02-05"
    assert analysis["observation_count"] == 5
    assert (analysis["period_start"], analysis["period_end"]) == ("2026-01-01", "2026-02-12")


def test_a_single_observation_has_no_changes_or_range_position():
    analysis = analyze_gold_history(_rows(("2026-01-01", 100.0)))

    assert analysis["previous_price"] is None and analysis["one_session_change_pct"] is None
    assert analysis["range_position_pct"] is None


def test_an_empty_series_is_rejected():
    with pytest.raises(ValueError):
        analyze_gold_history([])
