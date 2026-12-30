"""
What the Savings (Lumpsum) tab hands to the language model.

The comparison, rates, drawdowns, calendar years and rolling holding periods
are all calculated by the savings code. This module selects the final
numbers, adds the few counts a reader cares about (how many calendar years
gold won, the best and worst year), rounds everything, and labels it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from main.core.llm.overview_prompts import OverviewSubject
from main.core.llm.overview_prompts import load_prompt_template, render_prompt_template
from main.services.shared.overview_figures import round_tree
from main.services.shared.retail_pricing import VIEW_ORIGINAL, VIEW_RETAIL

TEMPLATE_PATH = Path(__file__).parent / "prompt_templates" / "savings_overview.txt"

LEADER_DESCRIPTIONS = {
    "gold": "gold finished ahead",
    "inr_savings": "the interest-bearing savings finished ahead",
    "tie": "gold and savings finished level",
}


def _summarize_calendar_years(calendar_years: list[Mapping[str, Any]]) -> dict[str, Any]:
    """Reduce the yearly rows to the best, worst and counts."""
    if not calendar_years:
        return {
            "years_counted": None,
            "years_gold_beat_savings": None,
            "best_year_for_gold": None,
            "worst_year_for_gold": None,
        }

    best_year = max(calendar_years, key=lambda row: row["gold_change_pct"])
    worst_year = min(calendar_years, key=lambda row: row["gold_change_pct"])
    return {
        "years_counted": len(calendar_years),
        "years_gold_beat_savings": sum(1 for row in calendar_years if row["gold_beat_savings"]),
        "best_year_for_gold": {
            "year": best_year["year"],
            "gold_change_pct": best_year["gold_change_pct"],
        },
        "worst_year_for_gold": {
            "year": worst_year["year"],
            "gold_change_pct": worst_year["gold_change_pct"],
        },
    }


def _build_view_facts(
    view: Mapping[str, Any], request: Mapping[str, Any]
) -> dict[str, Any]:
    """The figures of one view that the model is told about."""
    summary = view["summary"]
    comparison = dict(summary["comparison"])
    comparison["leader"] = LEADER_DESCRIPTIONS.get(comparison["leader"], comparison["leader"])

    facts = {
        "start_date": request["effective_start_date"],
        "end_date": request["end_date"],
        "holding_years": summary["holding_years"],
        "gold_grams": request["gold_grams"],
        "savings_interest_rate_pct": request["annual_interest_rate_pct"],
        "interest_compounding": request["compounding"],
        "gold": summary["gold"],
        "inr_savings": summary["inr_savings"],
        "comparison": comparison,
        "currency_effect": {
            key: view["currency_effect"][key]
            for key in (
                "gold_usd_change_pct",
                "usd_inr_change_pct",
                "retail_cost_effect_pct",
                "gold_inr_change_pct",
            )
        },
        "calendar_years": _summarize_calendar_years(view["calendar_years"]),
        "rolling_holding_periods": view["holding_period_outcomes"],
    }
    return round_tree(facts)


def build_savings_overview_facts(
    views: Mapping[str, Mapping[str, Any]], request: Mapping[str, Any]
) -> dict[str, dict[str, Any]]:
    """The facts for the original and retail views."""
    return {
        view_name: _build_view_facts(views[view_name], request)
        for view_name in (VIEW_ORIGINAL, VIEW_RETAIL)
    }


def build_savings_overview_subject(
    facts_by_view: Mapping[str, Mapping[str, Any]],
    retail_charge_pct: float,
) -> OverviewSubject:
    """Fill the lump-sum savings prompt template."""
    context = {
        "original": facts_by_view[VIEW_ORIGINAL],
        "retail": facts_by_view[VIEW_RETAIL],
        "retail_charge_pct": retail_charge_pct,
    }
    return OverviewSubject(
        feature_name="savings",
        view_names=(VIEW_ORIGINAL, VIEW_RETAIL),
        statistics_prompt=render_prompt_template(
            load_prompt_template(TEMPLATE_PATH), context
        ),
    )
