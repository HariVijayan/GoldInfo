"""
Checks that the numbers in an overview came from the statistics.

The model is told to copy numbers, never to calculate them. This check
verifies that: every figure written in the overview must match a figure in
the statistics it was given (allowing for rounding and for a sign dropped by
words such as "fell" or "down"). Figures that match nothing are returned so
they can be logged and exposed, which makes a hallucinated number visible
instead of silently trusted.
"""

from __future__ import annotations

import re
from typing import Any, Iterable

_NUMBER_PATTERN = re.compile(r"\d[\d,]*(?:\.\d+)?")

# A written figure may be rounded: 8,123.45 may appear as 8,123 or 8,100.
RELATIVE_TOLERANCE = 0.006
ABSOLUTE_TOLERANCE = 0.011

MAXIMUM_REPORTED_FIGURES = 20


def extract_figures(text: str) -> list[tuple[str, float]]:
    """Every number in the text, as written and as a value."""

    figures: list[tuple[str, float]] = []
    for match in _NUMBER_PATTERN.finditer(text):
        written_figure = match.group(0).rstrip(",")
        try:
            figure_value = float(written_figure.replace(",", ""))
        except ValueError:
            continue
        figures.append((written_figure, figure_value))
    return figures


def collect_fact_values(facts: Any) -> set[float]:
    """Every number in the statistics, including those inside date strings."""

    collected_values: set[float] = set()

    def visit(item: Any) -> None:
        if isinstance(item, bool) or item is None:
            return
        if isinstance(item, (int, float)):
            collected_values.add(abs(float(item)))
        elif isinstance(item, str):
            collected_values.update(value for _, value in extract_figures(item))
        elif isinstance(item, dict):
            for key, nested_item in item.items():
                visit(str(key))
                visit(nested_item)
        elif isinstance(item, Iterable):
            for nested_item in item:
                visit(nested_item)

    visit(facts)
    return collected_values


def _matches_any_fact(figure_value: float, fact_values: set[float]) -> bool:
    return any(
        abs(figure_value - fact_value)
        <= max(fact_value * RELATIVE_TOLERANCE, ABSOLUTE_TOLERANCE)
        for fact_value in fact_values
    )


def find_unverified_figures(overview_text: str, facts: Any) -> tuple[list[str], int]:
    """
    The figures in the text that match no statistic, and how many figures
    were checked in total.
    """

    fact_values = collect_fact_values(facts)
    checked_figures = extract_figures(overview_text)

    unverified_figures: list[str] = []
    for written_figure, figure_value in checked_figures:
        if written_figure in unverified_figures:
            continue
        if not _matches_any_fact(figure_value, fact_values):
            unverified_figures.append(written_figure)

    return unverified_figures[:MAXIMUM_REPORTED_FIGURES], len(checked_figures)
