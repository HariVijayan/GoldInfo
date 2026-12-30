"""Artifacts specific to the Price analysis: retail datasets and report."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from main.services.shared.artifact_files import (
    TEXT_MEDIA_TYPE,
    ArtifactFile,
    build_ai_overview_report_lines,
    build_csv_artifact,
    build_report_title,
    format_report_value,
)
from main.services.shared.conversion import TROY_OUNCE_GRAMS

FILENAME_GOLD_INR_PER_OUNCE_RETAIL = "gold_inr_per_ounce_retail.csv"
FILENAME_GOLD_INR_PER_GRAM_RETAIL = "gold_inr_per_gram_retail.csv"
FILENAME_ANALYSIS_REPORT = "analysis.txt"


def build_gold_inr_per_ounce_retail_artifact(
    retail_data: Mapping[str, Any], retail_charge_pct: float
) -> ArtifactFile:
    """The retail INR per ounce prices as CSV."""
    return build_csv_artifact(
        filename=FILENAME_GOLD_INR_PER_OUNCE_RETAIL,
        description=(
            "Gold in INR per troy ounce with the "
            f"{retail_charge_pct:g} percent retail charge added. The USD "
            "price and exchange rate are the original market values."
        ),
        column_names=["date", "gold_usd_per_ounce", "inr_per_usd", "gold_inr_per_ounce"],
        rows=retail_data["gold_inr_per_ounce"],
    )


def build_gold_inr_per_gram_retail_artifact(
    retail_data: Mapping[str, Any], retail_charge_pct: float
) -> ArtifactFile:
    """The retail INR per gram prices as CSV."""
    return build_csv_artifact(
        filename=FILENAME_GOLD_INR_PER_GRAM_RETAIL,
        description=(
            "Gold in INR per gram with the "
            f"{retail_charge_pct:g} percent retail charge added. The "
            "retail statistics in analysis.txt are calculated from this."
        ),
        column_names=["date", "gold_inr_per_ounce", "gold_inr_per_gram"],
        rows=retail_data["gold_inr_per_gram"],
    )


def build_analysis_report_artifact(
    *,
    run_id: str,
    run_started_at: str,
    request_parameters: Mapping[str, Any],
    analysis: Mapping[str, Any],
    dataset_metadata: Mapping[str, Mapping[str, Any]] | None,
    retail_charge_pct: float,
    retail_analysis: Mapping[str, Any],
    retail_dataset_metadata: Mapping[str, Mapping[str, Any]] | None,
    ai_overview: Mapping[str, Any] | None,
    buying_signal: Mapping[str, Any] | None = None,
) -> ArtifactFile:
    """The text report of a price analysis run."""
    lines: list[str] = [
        *build_report_title("ANALYSIS REPORT"),
        f"Run ID: {run_id}",
        f"Run started: {run_started_at}",
        f"Report generated: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "REQUEST",
        "-------",
    ]
    for name, value in request_parameters.items():
        lines.append(f"{name}: {format_report_value(value)}")

    lines += [
        "",
        "DATA SOURCES AND UNITS",
        "----------------------",
        f"Conversion constant: 1 troy ounce = {TROY_OUNCE_GRAMS} grams",
    ]
    for dataset in (dataset_metadata or {}).values():
        lines += [
            "",
            str(dataset.get("name", "Dataset")),
            f"  source: {dataset.get('source')}",
            f"  ticker: {dataset.get('ticker')}",
            f"  unit: {dataset.get('unit')}",
            f"  coverage: {dataset.get('first_observation_date')} to "
            f"{dataset.get('last_observation_date')}",
            f"  observations: {dataset.get('observation_count')}",
        ]

    lines += [
        "",
        "CALCULATED STATISTICS (INR per gram, calculated by Python)",
        "-----------------------------------------------------------",
    ]
    for name, value in analysis.items():
        lines.append(f"{name}: {format_report_value(value)}")

    lines += [
        "",
        "RETAIL VIEW",
        "===========",
        f"A flat {retail_charge_pct:g} percent retail charge is added to "
        "every INR price. Percentage changes are the same as in the "
        "original view; only rupee prices differ.",
        "",
    ]
    for dataset in (retail_dataset_metadata or {}).values():
        lines += [str(dataset.get("name", "Dataset")), f"  unit: {dataset.get('unit')}"]
    lines += [
        "",
        "CALCULATED STATISTICS, RETAIL (INR per gram)",
        "--------------------------------------------",
    ]
    for name, value in retail_analysis.items():
        lines.append(f"{name}: {format_report_value(value)}")

    if buying_signal and buying_signal.get("windows"):
        lines += [
            "",
            "BUYING SIGNAL (today's price against the average of earlier windows)",
            "-------------------------------------------------------------------",
            "Percentages are the same in the original and the retail view.",
        ]
        for window in buying_signal["windows"]:
            lines.append(
                f"{window['window']}: {window['rating']} "
                f"(difference {window['difference_pct']:+.2f}%, "
                f"average {window['average_price']:.2f}, "
                f"{window['observation_count']} observations)"
            )

    lines += build_ai_overview_report_lines(ai_overview)

    return {
        "filename": FILENAME_ANALYSIS_REPORT,
        "media_type": TEXT_MEDIA_TYPE,
        "description": (
            "Run parameters, data sources, calculated statistics, the "
            "buying signal, and the AI Overview in one readable report."
        ),
        "row_count": None,
        "content": "\n".join(lines),
    }
