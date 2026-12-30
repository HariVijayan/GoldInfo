"""
Rounding rules for the figures handed to the language model.

The model copies numbers; it must never see 8123.456789012 and be tempted to
shorten it. Every number that goes into an overview is rounded here, once,
with a fixed number of decimals per kind of number, so what the model copies
is exactly what a person would read.
"""

from __future__ import annotations

import math
from typing import Any, Mapping

RUPEE_DECIMALS = 2
PERCENT_DECIMALS = 2
RATIO_DECIMALS = 3
GRAM_DECIMALS = 4


def round_number(value: float | int | None, decimals: int = RUPEE_DECIMALS) -> float | None:
    """Round a number, passing None and non-finite values through as None."""

    if value is None or isinstance(value, bool):
        return None
    numeric_value = float(value)
    if not math.isfinite(numeric_value):
        return None
    return round(numeric_value, decimals)


def round_selected(
    source: Mapping[str, Any],
    rupee_keys: tuple[str, ...] = (),
    percent_keys: tuple[str, ...] = (),
    ratio_keys: tuple[str, ...] = (),
    gram_keys: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Pick the named keys out of a mapping and round each by its kind."""

    rounded: dict[str, Any] = {}
    for keys, decimals in (
        (rupee_keys, RUPEE_DECIMALS),
        (percent_keys, PERCENT_DECIMALS),
        (ratio_keys, RATIO_DECIMALS),
        (gram_keys, GRAM_DECIMALS),
    ):
        for key in keys:
            rounded[key] = round_number(source.get(key), decimals)
    return rounded


def _decimals_for_key(key_name: str) -> int:
    """How many decimals a figure is rounded to, judged by its name."""
    lowered_key = key_name.lower()
    if "grams" in lowered_key:
        return GRAM_DECIMALS
    if "ratio" in lowered_key:
        return RATIO_DECIMALS
    return PERCENT_DECIMALS if ("pct" in lowered_key or "points" in lowered_key) else RUPEE_DECIMALS


def round_tree(value: Any, key_name: str = "") -> Any:
    """
    Round every float in nested data by what its key name says it is:
    percentages and percentage points, gram amounts, ratios, or rupees.
    Integers, text and dates are left exactly as they are.
    """

    if isinstance(value, Mapping):
        return {key: round_tree(item, str(key)) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [round_tree(item, key_name) for item in value]
    if isinstance(value, float):
        return round_number(value, _decimals_for_key(key_name))
    return value
