"""
What the Historical analysis hands to the language model.

The statistics are already final (analysis_statistics.py, and the buying
signal in analysis_buying_signal.py). They are only rounded here and then
placed into the prompt template (prompt_templates/analysis_overview.txt); the
model receives nothing it would have to work out.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from main.core.llm.overview_prompts import OverviewSubject
from main.core.llm.prompt_templates import load_prompt_template, render_prompt_template
from main.services.shared.overview_figures import round_selected, round_tree
from main.services.shared.retail_pricing import VIEW_ORIGINAL, VIEW_RETAIL

TEMPLATE_PATH = Path(__file__).parent / "prompt_templates" / "analysis_overview.txt"

PERIOD_DESCRIPTIONS = {
    "5d": "the last 5 days",
    "1mo": "the last 1 month",
    "3mo": "the last 3 months",
    "6mo": "the last 6 months",
    "1y": "the last 1 year",
    "2y": "the last 2 years",
    "5y": "the last 5 years",
    "10y": "the last 10 years",
    "ytd": "the year so far",
    "max": "the full available history",
}


def _build_view_facts(analysis: Mapping[str, Any], period: str) -> dict[str, Any]:
    facts: dict[str, Any] = {
        "requested_period": period,
        "period_description": PERIOD_DESCRIPTIONS.get(period, period),
        "unit": analysis.get("unit"),
    }
    facts.update(
        round_selected(
            analysis,
            rupee_keys=(
                "latest_price",
                "previous_price",
                "historical_high",
                "historical_low",
            ),
            percent_keys=(
                "one_session_change_pct",
                "seven_day_change_pct",
                "thirty_day_change_pct",
                "range_position_pct",
                "distance_below_high_pct",
            ),
        )
    )
    for key in (
        "latest_observation_date",
        "historical_high_date",
        "historical_low_date",
        "period_start",
        "period_end",
        "observation_count",
    ):
        facts[key] = analysis.get(key)
    return facts


def _build_buying_signal_facts(buying_signal: Mapping[str, Any]) -> dict[str, Any]:
    headline = buying_signal.get("headline")
    return {
        "headline_label": headline["label"] if headline else None,
        "windows": [
            round_tree(
                {
                    "window": window["window"],
                    "label": window["label"],
                    "rating": window["rating"],
                    "difference_pct": window["difference_pct"],
                    "direction": window["direction"],
                    "sentence": window["sentence"],
                }
            )
            for window in buying_signal.get("windows", [])
        ],
    }


def build_analysis_overview_facts(
    original_analysis: Mapping[str, Any],
    retail_analysis: Mapping[str, Any],
    period: str,
    buying_signal: Mapping[str, Any],
    retail_buying_signal: Mapping[str, Any],
) -> dict[str, dict[str, Any]]:
    original_facts = _build_view_facts(original_analysis, period)
    retail_facts = _build_view_facts(retail_analysis, period)
    original_facts["buying_signal"] = _build_buying_signal_facts(buying_signal)
    retail_facts["buying_signal"] = _build_buying_signal_facts(retail_buying_signal)
    return {VIEW_ORIGINAL: original_facts, VIEW_RETAIL: retail_facts}


def build_analysis_overview_subject(
    facts_by_view: Mapping[str, Mapping[str, Any]],
    retail_charge_pct: float,
) -> OverviewSubject:
    context = {
        "original": facts_by_view[VIEW_ORIGINAL],
        "retail": facts_by_view[VIEW_RETAIL],
        "retail_charge_pct": retail_charge_pct,
        "buying_signal": facts_by_view[VIEW_ORIGINAL]["buying_signal"],
    }
    return OverviewSubject(
        feature_name="analysis",
        view_names=(VIEW_ORIGINAL, VIEW_RETAIL),
        statistics_prompt=render_prompt_template(
            load_prompt_template(TEMPLATE_PATH), context
        ),
    )
