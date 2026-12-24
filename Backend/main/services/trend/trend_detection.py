"""
Finds the spikes and falls in a daily price series.

A rolling average removes day-to-day noise. A trend ends only when that
average turns back from its extreme by a set share of the move threshold.
The turning day is then snapped to the real highest (or lowest) price
nearby, and becomes the inference date. A trend still running at the end of
the data has not turned yet, so it is deliberately not reported.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

import pandas as pd

DIRECTION_SPIKE = "spike"
DIRECTION_FALL = "fall"
PRICE_KEY = "gold_inr_per_gram"
# Keeps large thresholds usable: the pullback that ends a trend stops growing here.
MAXIMUM_REVERSAL_PCT = 10.0


@dataclass(frozen=True)
class TrendPeriod:
    direction: str
    trend_start_date: str
    # The last session before the inference date.
    trend_end_date: str
    inference_date: str
    trend_sessions: int
    start_price: float
    inference_price: float
    move_pct: float


def _find_turning_points(smoothed: Sequence[float], reversal: float) -> list[tuple[int, bool]]:
    """Confirmed turning points as (index, is_peak), oldest first."""

    turning_points: list[tuple[int, bool]] = []
    trend = 0  # 1 rising, -1 falling, 0 not known yet
    high_index = low_index = 0

    for index in range(1, len(smoothed)):
        price = smoothed[index]
        if price > smoothed[high_index]:
            high_index = index
        if price < smoothed[low_index]:
            low_index = index

        if trend >= 0 and price <= smoothed[high_index] * (1 - reversal):
            turning_points.append((high_index, True))
            trend, low_index = -1, index
        elif trend <= 0 and price >= smoothed[low_index] * (1 + reversal):
            turning_points.append((low_index, False))
            trend, high_index = 1, index

    return turning_points


def detect_trend_periods(
    rows: Sequence[dict[str, Any]],
    threshold_pct: float,
    rolling_window: int,
    reversal_ratio: float,
) -> list[TrendPeriod]:
    """Every confirmed move of at least threshold_pct, oldest first."""

    if len(rows) < 3:
        return []

    prices = [float(row[PRICE_KEY]) for row in rows]
    smoothed = pd.Series(prices).rolling(rolling_window, center=True, min_periods=1).mean().tolist()

    snapped: list[int] = []
    half_window = rolling_window // 2 + 1
    for index, is_peak in _find_turning_points(smoothed, min(threshold_pct * reversal_ratio, MAXIMUM_REVERSAL_PCT) / 100):
        earliest = max(index - half_window, snapped[-1] + 1 if snapped else 0)
        candidates = range(earliest, min(index + half_window + 1, len(prices)))
        if not candidates:
            continue
        choose = max if is_peak else min
        snapped.append(choose(candidates, key=prices.__getitem__))

    periods: list[TrendPeriod] = []
    for start, turn in zip(snapped, snapped[1:]):
        # The newest session cannot be a turning day: nothing came after it.
        if turn >= len(prices) - 1:
            continue
        move_pct = (prices[turn] / prices[start] - 1) * 100
        if abs(move_pct) < threshold_pct:
            continue
        periods.append(
            TrendPeriod(
                direction=DIRECTION_SPIKE if move_pct > 0 else DIRECTION_FALL,
                trend_start_date=str(rows[start]["date"])[:10],
                trend_end_date=str(rows[turn - 1]["date"])[:10],
                inference_date=str(rows[turn]["date"])[:10],
                trend_sessions=turn - start,
                start_price=round(prices[start], 2),
                inference_price=round(prices[turn], 2),
                move_pct=round(move_pct, 2),
            )
        )
    return periods
