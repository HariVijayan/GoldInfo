import math

import numpy as np
import pandas as pd
import pytest

from main.services.savings import savings_calculations as calc


def test_non_finite_numbers_become_none_and_percent_scales():
    assert calc.finite_or_none(None) is None
    assert calc.finite_or_none(float("inf")) is None
    assert calc.finite_or_none(2) == 2.0
    assert calc.to_percent(0.125) == pytest.approx(12.5) and calc.to_percent(None) is None


@pytest.mark.parametrize(
    ("mode", "years", "expected"),
    [("simple", 2.0, 1.2), ("yearly", 2.0, 1.1025), ("quarterly", 1.0, (1 + 0.1 / 4) ** 4), ("monthly", 0.5, (1 + 0.1 / 12) ** 6)],
)
def test_growth_factor_per_compounding_mode(mode, years, expected):
    rate = 0.10 if mode != "yearly" else 0.05
    if mode == "simple":
        rate = 0.10
    if mode == "yearly":
        assert calc.calculate_savings_growth_factor(0.05, "yearly", years) == pytest.approx(expected)
    else:
        assert calc.calculate_savings_growth_factor(rate, mode, years) == pytest.approx(expected)


def test_effective_annual_yield_exceeds_the_nominal_rate_when_compounding():
    assert calc.calculate_effective_annual_yield(0.12, "monthly") == pytest.approx(0.126825, rel=1e-4)
    assert calc.calculate_effective_annual_yield(0.12, "simple") is None


@pytest.mark.parametrize("mode", ["simple", "yearly", "quarterly", "monthly", "half_yearly"])
def test_break_even_rate_reproduces_the_target(mode):
    rate = calc.calculate_break_even_annual_rate(2000.0, 1000.0, mode, 7.0)

    assert calc.calculate_savings_growth_factor(rate, mode, 7.0) == pytest.approx(2.0)


@pytest.mark.parametrize("arguments", [(0, 1, "yearly", 1), (1, 0, "yearly", 1), (1, 1, "yearly", 0)])
def test_break_even_rate_is_none_for_unusable_inputs(arguments):
    assert calc.calculate_break_even_annual_rate(*arguments) is None


def test_annualized_growth():
    assert calc.calculate_annualized_growth(100, 200, 1) == pytest.approx(1.0)
    assert calc.calculate_annualized_growth(100, 400, 2) == pytest.approx(1.0)
    assert calc.calculate_annualized_growth(0, 5, 1) is None and calc.calculate_annualized_growth(1, 5, 0) is None


def _timeline(prices, start="2020-01-01", rate=0.06, grams=1.0, principal=100.0, compounding="yearly"):
    dates = pd.date_range(start, periods=len(prices), freq="D")
    return calc.build_value_timeline(dates, np.array(prices, dtype=float), grams, principal, rate, compounding)


def test_value_timeline_values_both_holdings_daily():
    timeline = _timeline([100, 110, 120])

    assert list(timeline[calc.GOLD_VALUE_COLUMN]) == [100, 110, 120]
    assert timeline[calc.INR_VALUE_COLUMN].iloc[0] == pytest.approx(100.0)
    assert timeline[calc.INR_VALUE_COLUMN].is_monotonic_increasing


def test_extremes_and_drawdown():
    values = pd.Series([100, 120, 90, 110, 130], index=pd.date_range("2020-01-01", periods=5))

    assert calc.find_extreme_value(values, True) == {"date": "2020-01-05", "value": 130.0}
    assert calc.find_extreme_value(values, False)["value"] == 90.0
    drawdown = calc.calculate_max_drawdown(values)
    assert drawdown["max_drawdown_pct"] == pytest.approx(-25.0)
    assert (drawdown["peak_date"], drawdown["trough_date"]) == ("2020-01-02", "2020-01-03")


def test_volatility_needs_enough_returns_and_is_positive_for_moves():
    assert calc.calculate_annualized_volatility_pct(pd.Series([100.0, 101.0])) is None
    assert calc.calculate_annualized_volatility_pct(pd.Series([100.0, 105.0, 99.0, 108.0])) > 0


def test_share_of_days_gold_ahead_compares_growth_multiples():
    timeline = _timeline([100, 130, 90, 140], rate=0.0)

    assert calc.calculate_share_of_days_gold_ahead_pct(timeline, 100.0, 100.0) == pytest.approx(200 / 3)
    assert calc.calculate_share_of_days_gold_ahead_pct(timeline.iloc[:1], 100.0, 100.0) is None


def test_currency_effect_parts_multiply_into_the_rupee_return():
    frame = pd.DataFrame(
        {"gold_usd_per_ounce": [2000.0, 2400.0], "inr_per_usd": [80.0, 88.0], "gold_inr_per_gram": [2000.0 * 80.0 / 31.1034768, 2400.0 * 88.0 / 31.1034768]},
        index=pd.date_range("2020-01-01", periods=2),
    )

    effect = calc.decompose_currency_effect(frame)

    assert effect["gold_usd_change_pct"] == pytest.approx(20.0)
    assert effect["usd_inr_change_pct"] == pytest.approx(10.0)
    combined = (1 + effect["gold_usd_change_pct"] / 100) * (1 + effect["usd_inr_change_pct"] / 100) - 1
    assert effect["gold_inr_change_pct"] == pytest.approx(combined * 100, rel=1e-3)


def test_calendar_years_chain_and_flag_the_winner():
    dates = pd.date_range("2020-01-01", "2022-12-31", freq="D")
    gold = np.linspace(100, 200, len(dates))
    timeline = calc.build_value_timeline(dates, gold, 1.0, 100.0, 0.05, "yearly")

    rows = calc.build_calendar_year_rows(timeline, gold_cost=100.0)

    assert [row["year"] for row in rows] == [2020, 2021, 2022]
    assert all(isinstance(row["gold_beat_savings"], bool) for row in rows)
    assert rows[0]["gold_change_pct"] > 0


def test_holding_periods_report_each_window_length_that_fits():
    dates = pd.date_range("2010-01-01", "2024-12-31", freq="D")
    gold = np.linspace(100, 400, len(dates))
    timeline = calc.build_value_timeline(dates, gold, 1.0, 100.0, 0.06, "yearly")

    outcomes = calc.build_holding_period_outcomes(timeline, 0.06, "yearly")

    assert [outcome["years"] for outcome in outcomes] == list(calc.HOLDING_PERIOD_WINDOW_YEARS)
    assert all(0 <= outcome["gold_beat_savings_share_pct"] <= 100 for outcome in outcomes)
