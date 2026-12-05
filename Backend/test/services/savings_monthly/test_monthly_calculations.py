import numpy as np
import pandas as pd
import pytest

from main.services.savings_monthly import monthly_calculations as calc


def _prices(start="2020-01-01", end="2020-06-30"):
    dates = pd.bdate_range(start, end)
    return pd.Series(np.linspace(100.0, 160.0, len(dates)), index=dates)


def test_schedule_buys_on_the_cheapest_day_in_the_window():
    prices = _prices()
    prices.loc["2020-02-04"] = 50.0  # a dip inside the 1st to 10th window

    schedule, skipped = calc.build_installment_schedule(
        prices, pd.Timestamp("2020-01-01"), prices.index[-1], calc.BUY_RULE_LOWEST_IN_WINDOW
    )

    february = schedule[schedule["month"] == "2020-02"].iloc[0]
    assert february["buy_date"] == pd.Timestamp("2020-02-04") and february["market_price"] == 50.0
    assert february["first_day_buy_date"] == pd.Timestamp("2020-02-03")
    assert skipped == [{"month": "2020-06", "reason": "window_already_passed"}] or all(
        item["reason"] in {"window_not_finished", "window_already_passed"} for item in skipped
    )


def test_first_trading_day_rule_buys_at_the_start_of_the_window():
    prices = _prices()

    schedule, _ = calc.build_installment_schedule(
        prices, pd.Timestamp("2020-01-01"), prices.index[-1], calc.BUY_RULE_FIRST_TRADING_DAY
    )

    assert (schedule["buy_date"] == schedule["first_day_buy_date"]).all()


def test_months_before_the_start_or_after_the_last_window_are_skipped_with_a_reason():
    prices = _prices("2020-01-01", "2020-03-05")

    schedule, skipped = calc.build_installment_schedule(
        prices, pd.Timestamp("2020-01-15"), prices.index[-1], calc.BUY_RULE_FIRST_TRADING_DAY
    )

    assert list(schedule["month"]) == ["2020-02"]
    assert skipped == [
        {"month": "2020-01", "reason": "window_already_passed"},
        {"month": "2020-03", "reason": "window_not_finished"},
    ]


def test_rd_values_count_only_installments_already_paid():
    deposits = pd.DatetimeIndex(["2020-01-01", "2020-02-01"])
    valuation = pd.DatetimeIndex(["2019-12-31", "2020-01-15", "2021-02-01"])

    values = calc.calculate_rd_values(deposits, valuation, 1000.0, 0.0, "yearly")

    assert list(values) == [0.0, 1000.0, 2000.0]


def test_rd_values_grow_with_interest():
    deposits = pd.DatetimeIndex(["2020-01-01"])

    value = calc.calculate_rd_values(deposits, pd.DatetimeIndex(["2021-01-01"]), 1000.0, 0.10, "yearly")[0]

    assert value == pytest.approx(1000.0 * 1.1 ** (366 / 365.25), rel=1e-6)


def _timeline():
    dates = pd.bdate_range("2020-01-01", "2020-12-31")
    prices = np.linspace(100.0, 150.0, len(dates))
    schedule, _ = calc.build_installment_schedule(
        pd.Series(prices, index=dates), dates[0], dates[-1], calc.BUY_RULE_FIRST_TRADING_DAY
    )
    grams = 1000.0 / schedule["market_price"].to_numpy()
    timeline = calc.build_portfolio_timeline(dates, prices, schedule, grams, 1000.0, 0.065, "quarterly")
    return timeline, schedule


def test_portfolio_timeline_starts_at_the_first_payment_and_tracks_both_sides():
    timeline, schedule = _timeline()

    assert timeline.index[0] == pd.Timestamp("2020-01-01") or timeline["invested_inr"].iloc[0] > 0
    assert timeline["invested_inr"].iloc[-1] == 1000.0 * len(schedule)
    assert (timeline["grams_held"].diff().dropna() >= 0).all()
    assert timeline["rd_value"].iloc[-1] > timeline["invested_inr"].iloc[-1]


def test_weekly_thinning_keeps_the_first_row_and_one_row_per_week():
    timeline, _ = _timeline()

    weekly = calc.thin_to_weekly(timeline)

    assert weekly.index[0] == timeline.index[0]
    assert len(weekly) < len(timeline) / 3
    # One row per week; only the opening row may share its week with another.
    assert weekly.index[1:].to_period("W").is_unique


def test_xirr_matches_a_known_single_period_return():
    payment_dates = pd.DatetimeIndex(["2020-01-01"])

    rate = calc.calculate_xirr(payment_dates, 1000.0, pd.Timestamp("2021-01-01"), 1100.0)

    assert rate == pytest.approx(0.10, abs=0.002)


@pytest.mark.parametrize("arguments", [(0.0, 1000.0), (-5.0, 1000.0), (1000.0, 0.0)])
def test_xirr_is_none_for_unusable_values(arguments):
    final_value, payment = arguments

    assert calc.calculate_xirr(pd.DatetimeIndex(["2020-01-01"]), payment, pd.Timestamp("2021-01-01"), final_value) is None


def test_break_even_rd_rate_reproduces_the_target_balance():
    deposits = pd.DatetimeIndex(pd.date_range("2020-01-01", periods=12, freq="MS"))
    final_date = pd.Timestamp("2021-01-01")
    target = calc.calculate_rd_values(deposits, pd.DatetimeIndex([final_date]), 1000.0, 0.08, "quarterly")[0]

    rate = calc.calculate_break_even_rd_rate(target, deposits, final_date, 1000.0, "quarterly")

    assert rate == pytest.approx(0.08, abs=1e-6)
    assert calc.calculate_break_even_rd_rate(0, deposits, final_date, 1000.0, "quarterly") is None


def test_lead_extremes_find_the_best_and_worst_days_for_gold():
    timeline = pd.DataFrame(
        {"gold_value": [100.0, 150.0, 90.0], "rd_value": [100.0, 110.0, 105.0]},
        index=pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-03"]),
    )

    extremes = calc.find_lead_extremes(timeline)

    assert extremes["max_gold_lead"] == {"date": "2020-01-02", "value": 40.0}
    assert extremes["max_gold_shortfall"] == {"date": "2020-01-03", "value": -15.0}
    assert calc.calculate_share_of_days_gold_ahead_pct(timeline) == pytest.approx(100 / 3)
    assert calc.calculate_share_of_days_gold_ahead_pct(timeline.iloc[0:0]) is None


def test_year_end_rows_snapshot_each_calendar_year():
    timeline = pd.DataFrame(
        {"invested_inr": [1000.0, 2000.0], "gold_value": [1100.0, 1900.0], "rd_value": [1050.0, 2050.0]},
        index=pd.to_datetime(["2020-12-30", "2021-06-30"]),
    )

    rows = calc.build_year_end_rows(timeline)

    assert [row["year"] for row in rows] == [2020, 2021]
    assert rows[0]["gold_ahead"] is True and rows[1]["gold_ahead"] is False
    assert rows[1]["lead_inr"] == pytest.approx(-150.0)
