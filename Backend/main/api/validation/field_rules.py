"""
Checks for one request value each. Strict on purpose: "5" is not a number and
"yes" is not a boolean. A check returns None when the value is acceptable, else
what it should have been.
"""

from __future__ import annotations

import math
import re
from datetime import date
from typing import Any, Callable, Iterable

Check = Callable[[Any], "str | None"]

_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def one_of(allowed: Iterable[str]) -> Check:
    """Build a check that accepts only the listed values."""
    values = tuple(allowed)

    def check(value: Any) -> str | None:
        """Return a complaint unless the value is one of the allowed ones."""
        return None if isinstance(value, str) and value in values else f"must be one of {', '.join(values)}"

    return check


def number(minimum: float, maximum: float, *, above_minimum: bool = False) -> Check:
    """Build a check for a finite number within a range."""
    lower = "above" if above_minimum else "from"

    def check(value: Any) -> str | None:
        """Return a complaint unless the value is a number in range."""
        # bool is a subclass of int in Python, so it is excluded by name.
        is_number = isinstance(value, (int, float)) and not isinstance(value, bool)
        if is_number and math.isfinite(value) and value <= maximum:
            if value > minimum or (value == minimum and not above_minimum):
                return None
        return f"must be a number {lower} {minimum:g} up to {maximum:g}"

    return check


def whole_number(minimum: int, maximum: int) -> Check:
    """Build a check for an integer within a range."""
    def check(value: Any) -> str | None:
        """Return a complaint unless the value is an integer in range."""
        is_whole = isinstance(value, int) and not isinstance(value, bool)
        return None if is_whole and minimum <= value <= maximum else f"must be a whole number from {minimum} to {maximum}"

    return check


def boolean(value: Any) -> str | None:
    """Return a complaint unless the value is true or false."""
    return None if isinstance(value, bool) else "must be true or false"


def iso_date(value: Any) -> str | None:
    """Return a complaint unless the value is a YYYY-MM-DD date."""
    if isinstance(value, str) and _ISO_DATE.fullmatch(value):
        try:
            date.fromisoformat(value)
            return None
        except ValueError:
            pass
    return "must be a real date written as YYYY-MM-DD"


def text_matching(pattern: re.Pattern[str], maximum_length: int) -> Check:
    """Build a check for text of limited length matching a pattern."""
    def check(value: Any) -> str | None:
        """Return a complaint unless the text is short enough and matches."""
        acceptable = isinstance(value, str) and 0 < len(value) <= maximum_length and pattern.fullmatch(value)
        return None if acceptable else "is not a valid model name"

    return check
