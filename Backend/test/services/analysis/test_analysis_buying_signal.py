import math

import pandas as pd
import pytest

from main.services.analysis import analysis_buying_signal as signal


def _rows(prices, end="2026-11-20"):
    dates = pd.bdate_range(end=end, periods=len(prices))
    return [{"date": day.date().isoformat(), "gold_inr_per_gram": float(price)} for day, price in zip(dates, prices)]


def _flat_then(last_price, count=300, base=100.0):
    return _rows([base] * (count - 1) + [last_price])


@pytest.mark.parametrize(
    ("difference_pct", "window_days", "expected"),
    [
        (-5.0, 7, "Best"), (-0.5, 7, "Good"), (0.0, 7, "Okay"), (0.5, 7, "Bad"), (5.0, 7, "Terrible"),
        # The same gap means less over a longer window, so the bands widen with the window.
        (-2.0, 365, "Okay"), (-10.0, 365, "Best"), (3.0, 365, "Bad"),
    ],
)
def test_ratings_follow_the_bands_of_the_window(difference_pct, window_days, expected):
    assert signal.rate_difference(difference_pct, window_days) == expected


def test_the_band_edges_are_exact():
    one_week_swing = signal.TYPICAL_SWING_PCT_PER_SQRT_WEEK

    assert signal.rate_difference(-signal.GOOD_BAND_IN_SWINGS * one_week_swing, 7) == "Best"
    assert signal.rate_difference(-signal.OKAY_BAND_IN_SWINGS * one_week_swing, 7) == "Good"
    assert signal.rate_difference(signal.OKAY_BAND_IN_SWINGS * one_week_swing, 7) == "Bad"
    assert signal.rate_difference(signal.GOOD_BAND_IN_SWINGS * one_week_swing, 7) == "Terrible"


@pytest.mark.parametrize(
    ("difference_pct", "direction", "gap_words"),
    [(-4.2, "cheaper", "4.2% cheaper compared to"), (6.789, "pricier", "6.8% pricier compared to"), (0.01, "level", "about the same as")],
)
def test_the_sentence_names_the_label_and_the_gap(difference_pct, direction, gap_words):
    found_direction, sentence = signal.describe_comparison("1 month", "Good", difference_pct)

    assert found_direction == direction
    assert sentence == (
        f"Compared to the previous 1 month, today's price is Good for buying gold as gold is {gap_words} the average of that period."
    )


def test_the_full_period_sentence_has_its_own_wording():
    _, sentence = signal.describe_comparison("full period", "Okay", 0.0)

    assert sentence.startswith("Compared to the full period, today's price is Okay")


def test_a_cheaper_price_than_the_average_rates_well():
    result = signal.build_buying_signal(_flat_then(90.0), "1y")

    one_week = result["windows"][0]
    assert one_week["window"] == "1W" and one_week["difference_pct"] == pytest.approx(-10.0)
    assert one_week["direction"] == "cheaper" and one_week["rating"] == "Best"
    assert one_week["average_price"] == pytest.approx(100.0)


def test_the_average_excludes_todays_price():
    result = signal.build_buying_signal(_flat_then(1000.0), "1y")

    assert result["windows"][0]["average_price"] == pytest.approx(100.0)  # not pulled up by today


def test_windows_longer_than_the_data_are_left_out():
    result = signal.build_buying_signal(_flat_then(100.0, count=120), "3mo")  # about 5.5 months of data

    labels = [window["window"] for window in result["windows"]]
    assert labels == ["1W", "2W", "3W", "1M", "2M", "3M"]
    assert result["headline"]["window"] == "3M"


def test_a_year_of_data_reaches_the_one_year_window_within_the_tolerance():
    rows = _rows([100.0] * 261)  # 261 business days: just under a calendar year

    labels = [window["window"] for window in signal.build_buying_signal(rows, "1y")["windows"]]

    assert labels[-1] == "1Y" and "2Y" not in labels


def test_max_adds_the_full_period_window_and_makes_it_the_headline():
    rows = _rows([100.0] * 3000)  # about 11.5 years

    result = signal.build_buying_signal(rows, "max")
    labels = [window["window"] for window in result["windows"]]

    assert labels[-3:] == ["5Y", "10Y", "MAX"]
    assert result["headline"]["window"] == "MAX"
    assert result["headline"]["sentence"].startswith("Compared to the full period")


def test_a_period_other_than_max_has_no_max_window():
    labels = [w["window"] for w in signal.build_buying_signal(_rows([100.0] * 3000), "10y")["windows"]]

    assert "MAX" not in labels


def test_too_little_data_gives_no_windows_and_no_headline():
    result = signal.build_buying_signal(_rows([100.0, 101.0, 102.0]), "5d")

    assert result["windows"] == [] and result["headline"] is None
    assert result["current_price"] == 102.0


def test_the_result_carries_the_scale_price_and_date():
    result = signal.build_buying_signal(_flat_then(100.0), "1y")

    assert result["rating_scale"] == ["Best", "Good", "Okay", "Bad", "Terrible"]
    assert result["latest_date"] == "2026-11-20" and result["unit"] == "INR/gram"
    assert all(math.isfinite(window["difference_pct"]) for window in result["windows"])


def test_a_retail_markup_leaves_the_percentages_unchanged():
    base_rows = _flat_then(90.0)
    retail_rows = [{**row, "gold_inr_per_gram": row["gold_inr_per_gram"] * 1.15} for row in base_rows]

    original = signal.build_buying_signal(base_rows, "1y")["windows"]
    retail = signal.build_buying_signal(retail_rows, "1y")["windows"]

    assert [w["rating"] for w in original] == [w["rating"] for w in retail]
    assert original[0]["difference_pct"] == pytest.approx(retail[0]["difference_pct"])
    assert retail[0]["average_price"] == pytest.approx(original[0]["average_price"] * 1.15)


def test_unsorted_input_is_handled_and_empty_input_is_rejected():
    rows = _flat_then(90.0)

    assert signal.build_buying_signal(list(reversed(rows)), "1y")["windows"][0]["difference_pct"] == pytest.approx(-10.0)
    with pytest.raises(ValueError):
        signal.build_buying_signal([], "1y")


def test_the_windows_match_the_charts_range_buttons():
    assert [window.key for window in signal.COMPARISON_WINDOWS] == [
        "1W", "2W", "3W", "1M", "2M", "3M", "6M", "9M", "1Y", "2Y", "3Y", "5Y", "10Y",
    ]
