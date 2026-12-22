"""What the Trend analysis hands to the language model."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from main.core.llm.overview_prompts import OverviewSubject, load_prompt_template, render_prompt_template
from main.services.analysis.analysis_overview import PERIOD_DESCRIPTIONS
from main.services.shared.retail_pricing import VIEW_ORIGINAL

TEMPLATE_PATH = Path(__file__).parent / "prompt_templates" / "trend_overview.txt"

# The largest moves only, so the prompt stays inside a small model's context.
MAXIMUM_PERIODS_IN_PROMPT = 8


def build_trend_overview_facts(
    periods: list[Mapping[str, Any]], history_period: str, threshold_pct: float
) -> dict[str, Any]:
    largest = sorted(periods, key=lambda item: abs(item["move_pct"]), reverse=True)
    chosen = sorted(largest[:MAXIMUM_PERIODS_IN_PROMPT], key=lambda item: item["inference_date"])
    facts = [
        {
            "direction": item["direction"],
            "trend_start_date": item["trend_start_date"],
            "inference_date": item["inference_date"],
            "trend_sessions": item["trend_sessions"],
            "move_pct": item["move_pct"],
            # Articles arrive sorted, so the first has the highest confidence.
            "headline": item["articles"][0]["title"].replace('"', "'") if item["articles"] else None,
        }
        for item in chosen
    ]
    return {
        "period_description": PERIOD_DESCRIPTIONS.get(history_period, history_period),
        "threshold_pct": threshold_pct,
        "period_count": len(facts),
        "periods": facts,
    }


def build_trend_overview_subject(facts: Mapping[str, Any]) -> OverviewSubject:
    # Percentage moves are the same with or without the retail charge, so one view is enough.
    return OverviewSubject(
        feature_name="trend",
        view_names=(VIEW_ORIGINAL,),
        statistics_prompt=render_prompt_template(
            load_prompt_template(TEMPLATE_PATH), {"original": facts}
        ),
    )
