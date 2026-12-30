"""Reading the model's answer: cleaning it, splitting it into views, and
checking the figures.

The model is asked for sections introduced by marker lines such as
[ORIGINAL] and [RETAIL]. Small models do not always obey, so the parser is
lenient about decoration (markdown bold, headings, colons) and returns None
when any section is missing; the caller then asks for each view separately.

Small models also answer in markdown (**bold**, ### headings, bullet lists)
even when told not to, so each section is stripped down to plain paragraphs.

The model is told to copy numbers, never to calculate them. The grounding
check verifies that: every figure written in the overview must match a figure
in the statistics it was given (allowing for rounding and for a sign dropped
by words such as "fell" or "down"). Figures that match nothing are returned so
they can be logged, which makes a made-up number visible instead of silently
trusted.
"""

from __future__ import annotations

import re
from typing import Any, Iterable, Sequence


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
        """Gather every number found in a nested value."""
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
    """Whether a written figure is one of the facts, allowing for rounding."""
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


# ---------------------------------------------------------------------------
# Removing markdown styling
# ---------------------------------------------------------------------------
# Small models often answer in markdown (**bold**, ### headings, bullet lists)
# even when told not to. The overview is shown as plain paragraphs, so the
# styling is removed here and only the words are kept.

_CODE_FENCE_LINE_PATTERN = re.compile(r"^\s*(```|~~~)")
_HEADING_LINE_PATTERN = re.compile(r"^\s{0,3}#{1,6}(\s|$)")
_STANDALONE_EMPHASIS_LINE_PATTERN = re.compile(r"^\s*(\*\*|__)[^*_\n]+(\*\*|__)\s*:?\s*$")
_HORIZONTAL_RULE_PATTERN = re.compile(r"^\s*([-*_=]\s*){3,}$")
_TABLE_SEPARATOR_PATTERN = re.compile(r"^\s*\|?(\s*:?-{2,}:?\s*\|)+\s*:?-*:?\s*\|?\s*$")
_BLOCKQUOTE_PATTERN = re.compile(r"^\s{0,3}>+\s?")
_BULLET_PATTERN = re.compile(r"^\s*[-*+\u2022\u25aa\u25cf\u25e6\u2023]\s+")
_NUMBERED_ITEM_PATTERN = re.compile(r"^\s*\d{1,2}[.)]\s+")
_IMAGE_PATTERN = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
_LINK_PATTERN = re.compile(r"\[([^\]]+)\]\([^)]*\)")
_INLINE_CODE_PATTERN = re.compile(r"`([^`]*)`")
_STRONG_PATTERN = re.compile(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1", re.DOTALL)
_EMPHASIS_STAR_PATTERN = re.compile(r"(?<![\w*])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])")
_EMPHASIS_UNDERSCORE_PATTERN = re.compile(r"(?<![\w_])_(?=[^\s_])(.+?)(?<=[^\s_])_(?![\w_])")
_STRAY_MARKER_PATTERN = re.compile(r"\*{2,}|_{2,}")
_DECORATIVE_SYMBOL_PATTERN = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")
_SPACE_RUN_PATTERN = re.compile(r"[ \t]{2,}")

SENTENCE_END_CHARACTERS = ".!?:;"


def _strip_inline_styling(text: str) -> str:
    """Remove markdown emphasis and links from a line."""
    text = _IMAGE_PATTERN.sub(r"\1", text)
    text = _LINK_PATTERN.sub(r"\1", text)
    text = _INLINE_CODE_PATTERN.sub(r"\1", text)
    text = _STRONG_PATTERN.sub(r"\2", text)
    text = _EMPHASIS_STAR_PATTERN.sub(r"\1", text)
    text = _EMPHASIS_UNDERSCORE_PATTERN.sub(r"\1", text)
    text = _STRAY_MARKER_PATTERN.sub("", text)
    return _SPACE_RUN_PATTERN.sub(" ", text).strip()


def _convert_table_row(line: str) -> str:
    """Turn a markdown table row into plain text."""
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    return ", ".join(cell for cell in cells if cell)


def clean_overview_text(model_text: str) -> str:
    """
    Plain paragraphs from a model answer: no headings, bold or italics, code
    marks, links, tables, quotes, bullets or emoji. List items become
    sentences, headings and label-only lines are dropped, and the lines of a
    paragraph are joined into one. A blank line still separates paragraphs.
    """

    paragraphs: list[list[str]] = [[]]
    is_in_code_block = False

    def start_new_paragraph() -> None:
        """Close the current paragraph."""
        if paragraphs[-1]:
            paragraphs.append([])

    for raw_line in _DECORATIVE_SYMBOL_PATTERN.sub("", model_text).splitlines():
        if _CODE_FENCE_LINE_PATTERN.match(raw_line):
            is_in_code_block = not is_in_code_block
            continue

        stripped_line = raw_line.strip()
        if not stripped_line:
            start_new_paragraph()
            continue

        if not is_in_code_block:
            if (
                _HEADING_LINE_PATTERN.match(raw_line)
                or _STANDALONE_EMPHASIS_LINE_PATTERN.match(raw_line)
                or _HORIZONTAL_RULE_PATTERN.match(raw_line)
                or _TABLE_SEPARATOR_PATTERN.match(raw_line)
            ):
                start_new_paragraph()
                continue

            is_list_item = bool(_BULLET_PATTERN.match(raw_line) or _NUMBERED_ITEM_PATTERN.match(raw_line))
            line = _BLOCKQUOTE_PATTERN.sub("", raw_line)
            line = _BULLET_PATTERN.sub("", line)
            line = _NUMBERED_ITEM_PATTERN.sub("", line)
            if "|" in line and line.strip().startswith("|"):
                line = _convert_table_row(line)
        else:
            is_list_item = False
            line = raw_line

        cleaned_line = _strip_inline_styling(line)
        if not cleaned_line:
            continue
        if is_list_item and cleaned_line[-1] not in SENTENCE_END_CHARACTERS:
            cleaned_line += "."
        paragraphs[-1].append(cleaned_line)

    return "\n\n".join(" ".join(lines) for lines in paragraphs if lines).strip()
