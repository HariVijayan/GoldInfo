"""What the Trend analysis hands to the language model."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from main.core.llm.overview_prompts import OverviewSubject, load_prompt_template, render_prompt_template
from main.services.analysis.analysis_overview import PERIOD_DESCRIPTIONS
from main.services.shared.retail_pricing import VIEW_ORIGINAL

TEMPLATE_PATH = Path(__file__).parent / "prompt_templates" / "trend_overview.txt"

# The largest moves of each direction only, to fit a small model's context.
MAXIMUM_PER_DIRECTION_IN_PROMPT = 4


def _largest(periods: list[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """The period with the biggest move."""
    return sorted(periods, key=lambda item: abs(item["move_pct"]), reverse=True)[:MAXIMUM_PER_DIRECTION_IN_PROMPT]


def build_trend_overview_facts(
    spikes: list[Mapping[str, Any]],
    falls: list[Mapping[str, Any]],
    history_period: str | None,
    data_start: str,
    data_end: str,
    spike_threshold_pct: float,
    fall_threshold_pct: float,
) -> dict[str, Any]:
    """The spikes, falls and headlines the model is told about."""
    chosen = sorted(_largest(spikes) + _largest(falls), key=lambda item: item["inference_date"])
    facts = []
    for item in chosen:
        # Headlines are listed by date, so the most confident one has to be picked.
        best = max(item["articles"], key=lambda article: article["confidence_pct"], default=None)
        facts.append(
            {
                "direction": item["direction"],
                "trend_start_date": item["trend_start_date"],
                "inference_date": item["inference_date"],
                "trend_sessions": item["trend_sessions"],
                "move_pct": item["move_pct"],
                "headline": best["title"].replace('"', "'") if best else None,
            }
        )
    return {
        "period_description": (
            PERIOD_DESCRIPTIONS.get(history_period, history_period)
            if history_period
            else f"{data_start} to {data_end}"
        ),
        "spike_threshold_pct": spike_threshold_pct,
        "fall_threshold_pct": fall_threshold_pct,
        "period_count": len(facts),
        "periods": facts,
    }


def build_trend_overview_subject(facts: Mapping[str, Any]) -> OverviewSubject:
    """Fill the trend prompt template."""
    # Percentage moves are the same with or without the retail charge, so one view is enough.
    return OverviewSubject(
        feature_name="trend",
        view_names=(VIEW_ORIGINAL,),
        statistics_prompt=render_prompt_template(
            load_prompt_template(TEMPLATE_PATH), {"original": facts}
        ),
    )
