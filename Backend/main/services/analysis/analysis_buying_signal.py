"""
Buying signal: is today's gold price a good one to buy at?

Today's price is compared with the average price over earlier windows (the
previous week, two weeks, month ... up to everything downloaded) and each
comparison gets a plain label: Best, Good, Okay, Bad or Terrible.

    difference = (today's price - average) / average

A negative difference means gold is cheaper than usual for that window. The
label comes from benchmarks, percentages the user can change:

    Best      at least best_pct cheaper than the average
    Good      at least good_pct cheaper (and not Best)
    Okay      anything in between
    Bad       at least bad_pct pricier
    Terrible  at least terrible_pct pricier

The default benchmarks come from the env file (APP_BUYING_SIGNAL_*). The
backend labels every window with them and returns the differences, so the
browser can relabel the same results with the user's own benchmarks without
asking again. This is a descriptive comparison with past prices, not a
prediction or advice.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

import pandas as pd

from main.core.config.settings import BuyingBenchmarks, get_settings

RATING_BEST = "Best"
RATING_GOOD = "Good"
RATING_OKAY = "Okay"
RATING_BAD = "Bad"
RATING_TERRIBLE = "Terrible"
RATING_SCALE = (RATING_BEST, RATING_GOOD, RATING_OKAY, RATING_BAD, RATING_TERRIBLE)

# A window counts as covered when the data starts no more than this many days
# after the window would begin. Absorbs weekends and holidays at the edge of
# the downloaded period. Same value as the charts' range buttons, but never
# more than a quarter of the window itself, so a 3-day download cannot pass
# for a week.
COVERAGE_TOLERANCE_DAYS = 7
COVERAGE_TOLERANCE_SHARE_OF_WINDOW = 0.25

MINIMUM_PRIOR_OBSERVATIONS = 2

# A difference computed from two floats can miss a benchmark by a hair (a price
# exactly 10% below the average may come out as 9.999999999999998). The label
# comparison allows for that; the frontend uses the same tolerance.
BENCHMARK_TOLERANCE_PCT = 1e-9

# A difference smaller than this (in percent) is described as "about level".
LEVEL_DIFFERENCE_PCT = 0.05

MAX_WINDOW_KEY = "MAX"
GRAM_PRICE_KEY = "gold_inr_per_gram"


@dataclass(frozen=True)
class ComparisonWindow:
    """One earlier period to compare today's price with, such as one week or two years."""

    key: str
    spoken_label: str
    days: int | None = None
    months: int | None = None


# Same windows, in the same order, as the charts' range buttons.
COMPARISON_WINDOWS = (
    ComparisonWindow("1W", "1 week", days=7),
    ComparisonWindow("2W", "2 weeks", days=14),
    ComparisonWindow("3W", "3 weeks", days=21),
    ComparisonWindow("1M", "1 month", months=1),
    ComparisonWindow("2M", "2 months", months=2),
    ComparisonWindow("3M", "3 months", months=3),
    ComparisonWindow("6M", "6 months", months=6),
    ComparisonWindow("9M", "9 months", months=9),
    ComparisonWindow("1Y", "1 year", months=12),
    ComparisonWindow("2Y", "2 years", months=24),
    ComparisonWindow("3Y", "3 years", months=36),
    ComparisonWindow("5Y", "5 years", months=60),
    ComparisonWindow("10Y", "10 years", months=120),
)
MAX_WINDOW = ComparisonWindow(MAX_WINDOW_KEY, "full period")


def rate_difference(difference_pct: float, benchmarks: BuyingBenchmarks) -> str:
    """The label for a price that is difference_pct above (+) or below (-) the average."""

    tolerance = BENCHMARK_TOLERANCE_PCT
    if -difference_pct + tolerance >= benchmarks.best_pct:
        return RATING_BEST
    if -difference_pct + tolerance >= benchmarks.good_pct:
        return RATING_GOOD
    if difference_pct + tolerance >= benchmarks.terrible_pct:
        return RATING_TERRIBLE
    if difference_pct + tolerance >= benchmarks.bad_pct:
        return RATING_BAD
    return RATING_OKAY


def describe_comparison(spoken_label: str, rating: str, difference_pct: float) -> tuple[str, str]:
    """The direction word and the plain sentence for one comparison."""

    if abs(difference_pct) < LEVEL_DIFFERENCE_PCT:
        direction = "level"
        gap_text = "about the same as"
    elif difference_pct < 0:
        direction = "cheaper"
        gap_text = f"{abs(difference_pct):.1f}% cheaper compared to"
    else:
        direction = "pricier"
        gap_text = f"{difference_pct:.1f}% pricier compared to"

    prefix = "Compared to the full period" if spoken_label == MAX_WINDOW.spoken_label else f"Compared to the previous {spoken_label}"
    sentence = (
        f"{prefix}, today's price is {rating} for buying gold "
        f"as gold is {gap_text} the average of that period."
    )
    return direction, sentence


def _window_start(latest_date: pd.Timestamp, window: ComparisonWindow, first_date: pd.Timestamp) -> pd.Timestamp:
    """The first date of a window, or None when the data does not reach back that far."""
    if window.key == MAX_WINDOW_KEY:
        return first_date
    if window.days is not None:
        return latest_date - pd.Timedelta(days=window.days)
    return latest_date - pd.DateOffset(months=window.months)


def _build_window_result(
    window: ComparisonWindow,
    prices: pd.Series,
    latest_date: pd.Timestamp,
    current_price: float,
    benchmarks: BuyingBenchmarks,
) -> dict[str, Any] | None:
    """Compare the current price with one window's average."""
    first_date = prices.index[0]
    window_start = _window_start(latest_date, window, first_date)

    if window.key != MAX_WINDOW_KEY:
        window_length_days = (latest_date - window_start).days
        tolerance_days = min(
            COVERAGE_TOLERANCE_DAYS, window_length_days * COVERAGE_TOLERANCE_SHARE_OF_WINDOW
        )
        if first_date > window_start + pd.Timedelta(days=tolerance_days):
            return None  # the downloaded data does not reach back this far

    prior_prices = prices[(prices.index >= window_start) & (prices.index < latest_date)]
    if len(prior_prices) < MINIMUM_PRIOR_OBSERVATIONS:
        return None

    average_price = float(prior_prices.mean())
    if average_price <= 0:
        return None

    difference_pct = (current_price - average_price) / average_price * 100
    window_days = max((latest_date - window_start).days, 1)
    rating = rate_difference(difference_pct, benchmarks)
    direction, sentence = describe_comparison(window.spoken_label, rating, difference_pct)

    return {
        "window": window.key,
        "label": window.spoken_label,
        "window_days": window_days,
        "observation_count": int(len(prior_prices)),
        "average_price": average_price,
        "current_price": current_price,
        "difference_pct": difference_pct,
        "direction": direction,
        "rating": rating,
        "sentence": sentence,
    }


def build_buying_signal(
    gram_price_rows: Sequence[dict[str, Any]],
    requested_period: str,
    benchmarks: BuyingBenchmarks | None = None,
) -> dict[str, Any]:
    """
    Compare the latest price with the average of every earlier window the
    data covers. The headline is the longest such window: for a one-year
    analysis it is the previous year, for "max" it is the full history.
    Labels use the given benchmarks, or the defaults from the settings.
    """

    benchmarks = benchmarks or get_settings().buying_benchmarks

    if not gram_price_rows:
        raise ValueError("A buying signal needs at least one price.")

    prices = pd.Series(
        [row[GRAM_PRICE_KEY] for row in gram_price_rows],
        index=pd.to_datetime([row["date"] for row in gram_price_rows]),
    ).sort_index()
    latest_date = prices.index[-1]
    current_price = float(prices.iloc[-1])

    candidate_windows = list(COMPARISON_WINDOWS)
    if requested_period == "max":
        candidate_windows.append(MAX_WINDOW)

    window_results = [
        result
        for result in (
            _build_window_result(window, prices, latest_date, current_price, benchmarks)
            for window in candidate_windows
        )
        if result is not None
    ]

    return {
        "unit": "INR/gram",
        "latest_date": latest_date.date().isoformat(),
        "current_price": current_price,
        "rating_scale": list(RATING_SCALE),
        "benchmarks": benchmarks.to_dict(),
        "headline": window_results[-1] if window_results else None,
        "windows": window_results,
    }
