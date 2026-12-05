"""
Prompts for the AI Overview.

The statistics handed to the model are final: Python already calculated,
rounded and labelled every number. Each tab fills its own prompt template
(see prompt_templates.py) with those numbers, so the model reads a written
briefing, not a table of keys. This module adds what is common to every tab:
the system rules, the required answer format, and a size estimate.

Small models follow a short, rigid instruction better than a long one, so the
rules are few and explicit.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

SYSTEM_PROMPT = """
You are GoldInfo, a plain-language writer for gold price statistics.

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


def build_system_message() -> dict[str, str]:
    return {"role": "system", "content": SYSTEM_PROMPT}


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
