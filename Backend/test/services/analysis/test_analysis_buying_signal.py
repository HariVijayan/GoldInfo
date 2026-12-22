import math

import pandas as pd
import pytest

from main.core.config.settings import BuyingBenchmarks
from main.services.analysis import analysis_buying_signal as signal

DEFAULTS = BuyingBenchmarks(best_pct=10, good_pct=3, bad_pct=3, terrible_pct=10)


def _rows(prices, end="2026-11-20"):
    dates = pd.bdate_range(end=end, periods=len(prices))
    return [{"date": day.date().isoformat(), "gold_inr_per_gram": float(price)} for day, price in zip(dates, prices)]


def _flat_then(last_price, count=300, base=100.0):
    return _rows([base] * (count - 1) + [last_price])


@pytest.mark.parametrize(
    ("difference_pct", "expected"),
    [
        (-25.0, "Best"), (-10.0, "Best"), (-9.99, "Good"), (-3.0, "Good"), (-2.99, "Okay"),
        (0.0, "Okay"), (2.99, "Okay"), (3.0, "Bad"), (9.99, "Bad"), (10.0, "Terrible"), (60.0, "Terrible"),
    ],
)
def test_ratings_follow_the_default_benchmarks_exactly(difference_pct, expected):
    assert signal.rate_difference(difference_pct, DEFAULTS) == expected


def test_a_hair_of_float_noise_at_a_benchmark_does_not_change_the_label():
    assert signal.rate_difference(-9.999999999999998, DEFAULTS) == "Best"
    assert signal.rate_difference(2.9999999999999996, DEFAULTS) == "Bad"
    assert signal.rate_difference(-9.99, DEFAULTS) == "Good"  # a real gap still counts


def test_the_same_gap_gets_the_same_label_for_every_window_length():
    # The benchmarks are plain percentages, so a window's length does not move them.
    labels = {window.key: signal.rate_difference(-4.0, DEFAULTS) for window in signal.COMPARISON_WINDOWS}

    assert set(labels.values()) == {"Good"}


def test_custom_benchmarks_change_the_labels():
    strict = BuyingBenchmarks(best_pct=50, good_pct=20, bad_pct=15, terrible_pct=40)

    assert signal.rate_difference(-30.0, strict) == "Good"
    assert signal.rate_difference(-30.0, DEFAULTS) == "Best"
    assert signal.rate_difference(45.0, strict) == "Terrible"
    assert signal.rate_difference(12.0, strict) == "Okay"
    assert signal.rate_difference(16.0, strict) == "Bad"


def test_benchmarks_do_not_have_to_be_symmetric():
    lopsided = BuyingBenchmarks(best_pct=5, good_pct=1, bad_pct=8, terrible_pct=20)

    assert signal.rate_difference(-6.0, lopsided) == "Best"
    assert signal.rate_difference(6.0, lopsided) == "Okay"  # pricier, but under the Bad benchmark
    assert signal.rate_difference(8.0, lopsided) == "Bad"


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
    result = signal.build_buying_signal(_flat_then(90.0), "1y", DEFAULTS)

    one_week = result["windows"][0]
    assert one_week["window"] == "1W" and one_week["difference_pct"] == pytest.approx(-10.0)
    assert one_week["direction"] == "cheaper" and one_week["rating"] == "Best"
    assert one_week["average_price"] == pytest.approx(100.0)


def test_the_default_benchmarks_come_from_the_settings(monkeypatch):
    from main.core.config.settings import reset_settings_cache

    monkeypatch.setenv("APP_BUYING_SIGNAL_BEST_PCT", "50")
    monkeypatch.setenv("APP_BUYING_SIGNAL_GOOD_PCT", "20")
    reset_settings_cache()

    result = signal.build_buying_signal(_flat_then(90.0), "1y")  # 10% cheaper

    assert result["benchmarks"] == {"best_pct": 50.0, "good_pct": 20.0, "bad_pct": 3.0, "terrible_pct": 10.0}
    assert result["windows"][0]["rating"] == "Okay"


def test_the_result_returns_the_benchmarks_it_used_so_the_screen_can_relabel():
    custom = BuyingBenchmarks(best_pct=12, good_pct=4, bad_pct=5, terrible_pct=15)

    result = signal.build_buying_signal(_flat_then(100.0), "1y", custom)

    assert result["benchmarks"] == {"best_pct": 12, "good_pct": 4, "bad_pct": 5, "terrible_pct": 15}


def test_the_average_excludes_todays_price():
    result = signal.build_buying_signal(_flat_then(1000.0), "1y", DEFAULTS)

    assert result["windows"][0]["average_price"] == pytest.approx(100.0)  # not pulled up by today


def test_windows_longer_than_the_data_are_left_out():
    result = signal.build_buying_signal(_flat_then(100.0, count=120), "3mo", DEFAULTS)  # about 5.5 months

    labels = [window["window"] for window in result["windows"]]
    assert labels == ["1W", "2W", "3W", "1M", "2M", "3M"]
    assert result["headline"]["window"] == "3M"


def test_a_year_of_data_reaches_the_one_year_window_within_the_tolerance():
    rows = _rows([100.0] * 261)  # 261 business days: just under a calendar year

    labels = [window["window"] for window in signal.build_buying_signal(rows, "1y", DEFAULTS)["windows"]]

    assert labels[-1] == "1Y" and "2Y" not in labels


def test_max_adds_the_full_period_window_and_makes_it_the_headline():
    rows = _rows([100.0] * 3000)  # about 11.5 years

    result = signal.build_buying_signal(rows, "max", DEFAULTS)
    labels = [window["window"] for window in result["windows"]]

    assert labels[-3:] == ["5Y", "10Y", "MAX"]
    assert result["headline"]["window"] == "MAX"
    assert result["headline"]["sentence"].startswith("Compared to the full period")


def test_a_period_other_than_max_has_no_max_window():
    labels = [w["window"] for w in signal.build_buying_signal(_rows([100.0] * 3000), "10y", DEFAULTS)["windows"]]

    assert "MAX" not in labels


def test_too_little_data_gives_no_windows_and_no_headline():
    result = signal.build_buying_signal(_rows([100.0, 101.0, 102.0]), "5d", DEFAULTS)

    assert result["windows"] == [] and result["headline"] is None
    assert result["current_price"] == 102.0


def test_the_result_carries_the_scale_price_and_date():
    result = signal.build_buying_signal(_flat_then(100.0), "1y", DEFAULTS)

    assert result["rating_scale"] == ["Best", "Good", "Okay", "Bad", "Terrible"]
    assert result["latest_date"] == "2026-11-20" and result["unit"] == "INR/gram"
    assert all(math.isfinite(window["difference_pct"]) for window in result["windows"])


def test_a_retail_markup_leaves_the_percentages_unchanged():
    base_rows = _flat_then(90.0)
    retail_rows = [{**row, "gold_inr_per_gram": row["gold_inr_per_gram"] * 1.15} for row in base_rows]

    original = signal.build_buying_signal(base_rows, "1y", DEFAULTS)["windows"]
    retail = signal.build_buying_signal(retail_rows, "1y", DEFAULTS)["windows"]

    assert [w["rating"] for w in original] == [w["rating"] for w in retail]
    assert original[0]["difference_pct"] == pytest.approx(retail[0]["difference_pct"])
    assert retail[0]["average_price"] == pytest.approx(original[0]["average_price"] * 1.15)


def test_unsorted_input_is_handled_and_empty_input_is_rejected():
    rows = _flat_then(90.0)

    result = signal.build_buying_signal(list(reversed(rows)), "1y", DEFAULTS)
    assert result["windows"][0]["difference_pct"] == pytest.approx(-10.0)
    with pytest.raises(ValueError):
        signal.build_buying_signal([], "1y", DEFAULTS)


def test_the_windows_match_the_charts_range_buttons():
    assert [window.key for window in signal.COMPARISON_WINDOWS] == [
        "1W", "2W", "3W", "1M", "2M", "3M", "6M", "9M", "1Y", "2Y", "3Y", "5Y", "10Y",
    ]
