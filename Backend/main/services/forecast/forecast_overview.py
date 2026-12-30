"""
What the Forecast hands to the language model.

Everything here is already calculated by the forecasting code: end-of-horizon
values, ranges, the path's highest and lowest points, and the backtest
results. This module only selects and rounds them, then places them into the
prompt template (prompt_templates/forecast_overview.txt). The model receives
no forecast points to scan and nothing to work out.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from main.core.llm.overview_prompts import OverviewSubject
from main.core.llm.overview_prompts import load_prompt_template, render_prompt_template
from main.services.shared.overview_figures import PERCENT_DECIMALS, round_number
from main.services.shared.retail_pricing import VIEW_ORIGINAL, VIEW_RETAIL

TEMPLATE_PATH = Path(__file__).parent / "prompt_templates" / "forecast_overview.txt"

GOLD_USD_KEY = "gold_usd_per_ounce"
INR_PER_USD_KEY = "inr_per_usd"
GOLD_INR_GRAM_KEY = "gold_inr_per_gram"

# The template names these series, so the facts use short keys.
FACT_KEYS_BY_SERIES = {
    GOLD_USD_KEY: "gold_usd",
    INR_PER_USD_KEY: "inr_per_usd",
    GOLD_INR_GRAM_KEY: "gold_inr_per_gram",
}


def _round_series_summary(summary: Mapping[str, Any]) -> dict[str, Any]:
    """Round one series' end-of-forecast figures."""
    forecast_value = summary["forecast"]
    range_width_pct = (
        (summary["upper"] - summary["lower"]) / forecast_value * 100
        if forecast_value
        else None
    )
    return {
        "latest": round_number(summary["latest"]),
        "forecast_at_end": round_number(forecast_value),
        "change_pct": round_number(summary["change_pct"], PERCENT_DECIMALS),
        "range_lower_at_end": round_number(summary["lower"]),
        "range_upper_at_end": round_number(summary["upper"]),
        "range_width_pct_of_forecast": round_number(range_width_pct, PERCENT_DECIMALS),
    }


def _find_path_extremes(path_values: list[tuple[str, float]]) -> dict[str, Any]:
    """The lowest and highest points along a forecast path."""
    highest_date, highest_value = max(path_values, key=lambda pair: pair[1])
    lowest_date, lowest_value = min(path_values, key=lambda pair: pair[1])
    return {
        "highest_forecast_value": round_number(highest_value),
        "highest_forecast_date": highest_date,
        "lowest_forecast_value": round_number(lowest_value),
        "lowest_forecast_date": lowest_date,
    }


def _summarize_backtest(model_details: Mapping[str, Any]) -> dict[str, Any]:
    """Reduce the backtest to what the model needs to know."""
    backtest = model_details.get("backtest")
    if not backtest:
        return {"origins_tested": None, "horizons": []}

    return {
        "origins_tested": backtest["origin_count"],
        "horizons": [
            {
                "horizon": result["horizon_label"],
                "model_error_pct": round_number(result["model_mape_pct"], PERCENT_DECIMALS),
                "no_change_error_pct": round_number(result["naive_mape_pct"], PERCENT_DECIMALS),
                "model_beats_no_change": result["model_beats_naive"],
            }
            for result in backtest["results"][GOLD_INR_GRAM_KEY]
        ],
    }


def build_forecast_overview_facts(
    request_parameters: Mapping[str, Any],
    forecast: Mapping[str, Any],
    retail_view: Mapping[str, Any],
    model_details: Mapping[str, Any],
) -> dict[str, dict[str, Any]]:
    """The facts for the original and retail views."""
    shared_facts = {
        "horizon_weeks": request_parameters["horizon_weeks"],
        "forecast_detail": forecast["frequency"],
        "start_date": forecast["start_date"],
        "end_date": forecast["end_date"],
        "range_level_pct": round(forecast["interval_level"] * 100),
        "backtest": _summarize_backtest(model_details),
    }

    original_path = [
        (point["date"], point[GOLD_INR_GRAM_KEY]) for point in forecast["points"]
    ]
    retail_path = [
        (point["date"], point[GOLD_INR_GRAM_KEY])
        for point in retail_view["forecast_points"]
    ]

    original_facts = {
        **shared_facts,
        **{
            fact_key: _round_series_summary(forecast["end_of_horizon"][series_key])
            for series_key, fact_key in FACT_KEYS_BY_SERIES.items()
        },
        "gram_path": _find_path_extremes(original_path),
    }
    retail_facts = {
        **shared_facts,
        "gold_inr_per_gram": _round_series_summary(retail_view["end_of_horizon"]),
        "gram_path": _find_path_extremes(retail_path),
    }
    return {VIEW_ORIGINAL: original_facts, VIEW_RETAIL: retail_facts}


def build_forecast_overview_subject(
    facts_by_view: Mapping[str, Mapping[str, Any]],
    retail_charge_pct: float,
) -> OverviewSubject:
    """Fill the forecast prompt template."""
    context = {
        "original": facts_by_view[VIEW_ORIGINAL],
        "retail": facts_by_view[VIEW_RETAIL],
        "retail_charge_pct": retail_charge_pct,
    }
    return OverviewSubject(
        feature_name="forecast",
        view_names=(VIEW_ORIGINAL, VIEW_RETAIL),
        statistics_prompt=render_prompt_template(
            load_prompt_template(TEMPLATE_PATH), context
        ),
    )
