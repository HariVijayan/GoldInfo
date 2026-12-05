"""
Fills a natural-language prompt template with finished statistics.

A template is a plain text file written as the briefing a person would give
a colleague, with the numbers left as placeholders:

    The latest price is {original.latest_price|rupees} per gram.

so the model reads "The latest price is 5,123.46 rupees per gram." instead of
a key and a number. Syntax:

    {path.to.value}            a value from the statistics, as plain text
    {path.to.value|format}     the value formatted (see FORMATTERS)
    [[ sentence with {x} ]]    optional: the whole sentence is dropped when
                               any value inside it is missing (None)
    {{each path.to.list}} ... {{end}}
                               repeats the text for every item of a list;
                               inside, {item.name} is a value of that item

A value that is missing outside an optional sentence reads "not available".
A path that does not exist at all is a mistake in the template, so it raises
PromptTemplateError (the tests catch it before it ships). A path that runs
into a missing parent (None) is simply a missing value.

Templates live next to the feature that fills them, in prompt_templates/.
"""

from __future__ import annotations

import math
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Mapping

NOT_AVAILABLE_TEXT = "not available"

_PLACEHOLDER_PATTERN = re.compile(r"\{([A-Za-z_][\w.]*)(?:\|([a-z_]+))?\}")
_OPTIONAL_PATTERN = re.compile(r"\[\[(.*?)\]\]", re.DOTALL)
_EACH_PATTERN = re.compile(r"\{\{each ([A-Za-z_][\w.]*)\}\}(.*?)\{\{end\}\}", re.DOTALL)
_BLANK_LINES_PATTERN = re.compile(r"\n{3,}")
_SPACES_BEFORE_NEWLINE_PATTERN = re.compile(r"[ \t]+\n")
_DOUBLE_SPACE_PATTERN = re.compile(r"(?<=\S) {2,}")

ITEM_NAME = "item"


class PromptTemplateError(Exception):
    """The template refers to something that does not exist or is malformed."""


def _trim_number(value: float, decimals: int) -> str:
    text = f"{value:,.{decimals}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def _format_date(value: Any) -> str:
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").strftime("%d %b %Y").lstrip("0")
    except ValueError:
        return str(value)


def _require_number(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise PromptTemplateError(f"Cannot format {value!r} as a number.")
    return float(value)


FORMATTERS: dict[str, Callable[[Any], str]] = {
    "text": str,
    "number": lambda value: _trim_number(_require_number(value), 2),
    "integer": lambda value: f"{round(_require_number(value)):,}",
    "rupees": lambda value: f"{_require_number(value):,.2f} rupees",
    "dollars": lambda value: f"{_require_number(value):,.2f} US dollars",
    "percent": lambda value: f"{_require_number(value):.2f}%",
    "signed_percent": lambda value: f"{_require_number(value):+.2f}%",
    "trimmed_percent": lambda value: f"{_trim_number(_require_number(value), 2)}%",
    "grams": lambda value: _trim_number(_require_number(value), 4),
    "date": _format_date,
    "yes_no": lambda value: "yes" if value else "no",
}


def load_prompt_template(template_path: Path) -> str:
    return template_path.read_text(encoding="utf-8")


def _lookup(context: Mapping[str, Any], dotted_path: str) -> Any:
    current_value: Any = context
    for path_part in dotted_path.split("."):
        if current_value is None:
            return None  # a missing parent means a missing value, which optional sentences drop
        if not isinstance(current_value, Mapping) or path_part not in current_value:
            raise PromptTemplateError(f"The template refers to '{dotted_path}', which does not exist.")
        current_value = current_value[path_part]
    return current_value


def _render_placeholders(text: str, context: Mapping[str, Any]) -> str:
    """Optional sentences first, then every remaining placeholder."""

    def render_optional(match: re.Match[str]) -> str:
        optional_text = match.group(1)
        for placeholder in _PLACEHOLDER_PATTERN.finditer(optional_text):
            if _lookup(context, placeholder.group(1)) is None:
                return ""
        return optional_text

    def render_placeholder(match: re.Match[str]) -> str:
        value = _lookup(context, match.group(1))
        if value is None:
            return NOT_AVAILABLE_TEXT
        formatter_name = match.group(2) or "text"
        if formatter_name not in FORMATTERS:
            raise PromptTemplateError(f"Unknown format '{formatter_name}'.")
        return FORMATTERS[formatter_name](value)

    with_optionals = _OPTIONAL_PATTERN.sub(render_optional, text)
    return _PLACEHOLDER_PATTERN.sub(render_placeholder, with_optionals)


def _render_each_block(match: re.Match[str], context: Mapping[str, Any]) -> str:
    items = _lookup(context, match.group(1))
    if not isinstance(items, list):
        raise PromptTemplateError(f"'{match.group(1)}' is not a list.")

    rendered_items = [
        _render_placeholders(match.group(2).strip("\n"), {**context, ITEM_NAME: item})
        for item in items
    ]
    return "\n".join(rendered_items)


def _tidy(text: str) -> str:
    """Remove the gaps left where optional sentences were dropped."""

    without_trailing_spaces = _SPACES_BEFORE_NEWLINE_PATTERN.sub("\n", text)
    single_spaced = _DOUBLE_SPACE_PATTERN.sub(" ", without_trailing_spaces)
    return _BLANK_LINES_PATTERN.sub("\n\n", single_spaced).strip()


def render_prompt_template(template_text: str, context: Mapping[str, Any]) -> str:
    with_lists = _EACH_PATTERN.sub(lambda match: _render_each_block(match, context), template_text)
    return _tidy(_render_placeholders(with_lists, context))
