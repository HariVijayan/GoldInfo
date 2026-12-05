"""
Splits one model answer into its views.

The model is asked for sections introduced by marker lines such as
[ORIGINAL] and [RETAIL]. Small models do not always obey, so the parser is
lenient about decoration (markdown bold, headings, colons) and returns None
when any section is missing; the caller then asks for each view separately.
"""

from __future__ import annotations

import re
from typing import Sequence

_DECORATION_PATTERN = re.compile(r"[\s#*_>\-:\[\]()`]+")
_HEADER_WORDS = {"price", "prices", "view", "section", "rate", "rates"}
MAXIMUM_MARKER_WORDS = 3


def _marker_view_name(line: str, view_names: Sequence[str]) -> str | None:
    """Return the view name if the line is a section marker."""

    words = [
        word
        for word in _DECORATION_PATTERN.sub(" ", line).lower().split()
        if word
    ]
    if not words or len(words) > MAXIMUM_MARKER_WORDS:
        return None
    if words[0] in view_names and all(extra in _HEADER_WORDS for extra in words[1:]):
        return words[0]
    return None


def parse_sectioned_answer(
    model_text: str, view_names: Sequence[str]
) -> dict[str, str] | None:
    """Split the answer by marker lines. None if any section is missing or empty."""

    normalized_view_names = [view_name.lower() for view_name in view_names]
    sections: dict[str, list[str]] = {name: [] for name in normalized_view_names}
    current_section: str | None = None

    for line in model_text.splitlines():
        marker_name = _marker_view_name(line, normalized_view_names)
        if marker_name is not None:
            current_section = marker_name
            continue
        if current_section is not None:
            sections[current_section].append(line)

    parsed_sections = {
        name: "\n".join(lines).strip() for name, lines in sections.items()
    }
    return parsed_sections if all(parsed_sections.values()) else None
