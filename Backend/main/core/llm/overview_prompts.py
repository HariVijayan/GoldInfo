"""Prompts for the AI Overview: the template engine and the shared rules.

The statistics handed to the model are final: Python already calculated,
rounded and labelled every number. Each tab fills its own prompt template
with those numbers, so the model reads a written briefing, not a table of
keys. This module holds the engine that fills a template, and what is common
to every tab: the system rules, the required answer format, and a size
estimate. Small models follow a short, rigid instruction better than a long
one, so the rules are few and explicit.

Prompt templates
----------------
A template is a plain text file written as the briefing a person would give a
colleague, with the numbers left as placeholders:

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

from dataclasses import dataclass
from datetime import datetime
import math
from pathlib import Path
import re
from typing import Any, Callable, Mapping

from main.core.config.settings import get_settings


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
    """Format a number without needless trailing zeros."""
    text = f"{value:,.{decimals}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def _format_date(value: Any) -> str:
    """Write an ISO date the way a person would."""
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").strftime("%d %b %Y").lstrip("0")
    except ValueError:
        return str(value)


def _require_number(value: Any) -> float:
    """Return the value as a number, or fail the template."""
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
    """Read a feature's prompt template file."""
    return template_path.read_text(encoding="utf-8")


def _lookup(context: Mapping[str, Any], dotted_path: str) -> Any:
    """Find a value by its dotted path in the facts."""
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
        """Fill an optional block, or drop it when a value is missing."""
        optional_text = match.group(1)
        for placeholder in _PLACEHOLDER_PATTERN.finditer(optional_text):
            if _lookup(context, placeholder.group(1)) is None:
                return ""
        return optional_text

    def render_placeholder(match: re.Match[str]) -> str:
        """Fill one placeholder with its formatted value."""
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
    """Repeat a block once for each item of a list."""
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
    """Fill a template with the finished statistics."""
    with_lists = _EACH_PATTERN.sub(lambda match: _render_each_block(match, context), template_text)
    return _tidy(_render_placeholders(with_lists, context))


SYSTEM_PROMPT_TEMPLATE = """
You are the {project_name} assistant, a plain-language writer for gold price statistics.

All numbers you receive were calculated by Python and are final. Your only
job is to summarize them for a reader who will not look at the individual
statistics.

Rules:
- Use only the numbers you are given. Copy them exactly as written.
- Never calculate, round, estimate or invent a number.
- Do not repeat every statistic. Choose the two or three facts that matter
  most for the values you see, and highlight those.
- Never predict prices beyond what the statistics state.
- Never give investment, buying or selling advice.
- If a statistic is missing or "not available", leave it out.
- Be concise, factual and easy to read.
- Write plain text only, with no markdown, no headings, no bold or italics, no bullet points, no tables and no emoji. Write normal sentences in paragraphs.
""".strip()


# English prose with many numbers costs roughly one token per three characters.
CHARACTERS_PER_TOKEN = 3.0


@dataclass(frozen=True)
class OverviewSubject:
    """What one tab's overview is about: its filled prompt and its views."""

    feature_name: str
    # The view names, in the order the answer's sections must appear.
    view_names: tuple[str, ...]
    # The tab's template with every placeholder filled by its final statistics.
    statistics_prompt: str


def estimate_token_count(text: str) -> int:
    """A cautious estimate, good enough to keep a prompt inside a context window."""

    return math.ceil(len(text) / CHARACTERS_PER_TOKEN)


def build_system_prompt() -> str:
    """The fixed instructions that keep the model to summarizing."""
    return SYSTEM_PROMPT_TEMPLATE.format(project_name=get_settings().project_name)


def build_system_message() -> dict[str, str]:
    """The instructions as a chat message."""
    return {"role": "system", "content": build_system_prompt()}


def build_combined_prompt(subject: OverviewSubject) -> str:
    """The briefing, then a request for every view under its own marker line."""

    marker_example = "\n".join(
        f"[{view_name.upper()}]\n(overview using the {view_name.upper()} statistics)"
        for view_name in subject.view_names
    )

    return (
        f"{subject.statistics_prompt}\n\n"
        f"Write exactly {len(subject.view_names)} sections, one for each view. "
        "Start each section with its marker alone on a line, in this "
        f"order:\n{marker_example}"
    )


def build_single_view_prompt(subject: OverviewSubject, view_name: str) -> str:
    """Fallback prompt for one view, used when the combined answer is unusable."""

    return (
        f"{subject.statistics_prompt}\n\n"
        f"Write only the overview for the {view_name.upper()} view. "
        "Do not write a marker line."
    )
