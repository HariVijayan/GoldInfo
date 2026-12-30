"""
What the Savings (Monthly) tab hands to the language model.

Installments, XIRR, break-even rates, lead extremes and year-end snapshots
are all calculated by the monthly savings code. This module selects the
final numbers, adds a small count of year-ends won, rounds and labels them.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from main.core.llm.overview_prompts import OverviewSubject
from main.core.llm.overview_prompts import load_prompt_template, render_prompt_template
from main.services.shared.overview_figures import round_tree
from main.services.shared.retail_pricing import VIEW_ORIGINAL, VIEW_RETAIL

TEMPLATE_PATH = Path(__file__).parent / "prompt_templates" / "savings_monthly_overview.txt"

LEADER_DESCRIPTIONS = {
    "gold": "gold finished ahead",
    "inr_rd": "the recurring deposit finished ahead",
    "tie": "gold and the recurring deposit finished level",
}

BUY_RULE_DESCRIPTIONS = {
    "lowest_in_window": "each month's gold bought on the cheapest day from the 1st to the 10th",
    "first_trading_day": "each month's gold bought on the first trading day",
}


def _summarize_year_ends(year_end_rows: list[Mapping[str, Any]]) -> dict[str, Any]:
    """Reduce the year-end rows to what the model needs."""
    if not year_end_rows:
        return {
            "year_ends_counted": None,
            "year_ends_gold_ahead": None,
            "latest_snapshot": None,
        }

    latest_row = year_end_rows[-1]
    return {
        "year_ends_counted": len(year_end_rows),
        "year_ends_gold_ahead": sum(1 for row in year_end_rows if row["gold_ahead"]),
        "latest_snapshot": {
            "year": latest_row["year"],
            "as_of_date": latest_row["as_of_date"],
            "invested_inr": latest_row["invested_inr"],
            "gold_value": latest_row["gold_value"],
            "rd_value": latest_row["rd_value"],
        },
    }


def _build_view_facts(
    view: Mapping[str, Any],
    request: Mapping[str, Any],
    skipped_month_count: int,
) -> dict[str, Any]:
    """The figures of one view that the model is told about."""
    summary = view["summary"]
    comparison = dict(summary["comparison"])
    comparison["leader"] = LEADER_DESCRIPTIONS.get(comparison["leader"], comparison["leader"])

    facts = {
        "first_deposit_date": summary["first_deposit_date"],
        "last_deposit_date": summary["last_deposit_date"],
        "end_date": request["end_date"],
        "installment_count": summary["installment_count"],
        "months_left_out": skipped_month_count,
        "monthly_investment_inr": request["monthly_investment_inr"],
        "total_invested_inr": summary["total_invested_inr"],
        "holding_years": summary["holding_years"],
        "rd_interest_rate_pct": request["annual_interest_rate_pct"],
        "interest_compounding": request["compounding"],
        "gold_buying_rule": BUY_RULE_DESCRIPTIONS.get(request["buy_rule"], request["buy_rule"]),
        "gold": summary["gold"],
        "inr_rd": summary["inr_rd"],
        "comparison": comparison,
        "year_ends": _summarize_year_ends(view["year_end_rows"]),
    }
    return round_tree(facts)


def build_monthly_overview_facts(
    views: Mapping[str, Mapping[str, Any]],
    request: Mapping[str, Any],
    skipped_months: list[Mapping[str, str]],
) -> dict[str, dict[str, Any]]:
    """The facts for the original and retail views."""
    return {
        view_name: _build_view_facts(views[view_name], request, len(skipped_months))
        for view_name in (VIEW_ORIGINAL, VIEW_RETAIL)
    }


def build_monthly_overview_subject(
    facts_by_view: Mapping[str, Mapping[str, Any]],
    retail_charge_pct: float,
) -> OverviewSubject:
    """Fill the monthly savings prompt template."""
    context = {
        "original": facts_by_view[VIEW_ORIGINAL],
        "retail": facts_by_view[VIEW_RETAIL],
        "retail_charge_pct": retail_charge_pct,
    }
    return OverviewSubject(
        feature_name="savings_monthly",
        view_names=(VIEW_ORIGINAL, VIEW_RETAIL),
        statistics_prompt=render_prompt_template(
            load_prompt_template(TEMPLATE_PATH), context
        ),
    )
