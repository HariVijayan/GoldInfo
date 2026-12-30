"""Artifacts specific to the Savings (Lumpsum) comparison."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from main.services.shared.artifact_files import (
    TEXT_MEDIA_TYPE,
    ArtifactFile,
    append_mapping_lines,
    build_ai_overview_report_lines,
    build_csv_artifact,
    build_report_title,
    format_report_value,
)

FILENAME_SAVINGS_TIMELINE = "savings_timeline.csv"
FILENAME_SAVINGS_TIMELINE_RETAIL = "savings_timeline_retail.csv"
FILENAME_SAVINGS_REPORT = "savings_report.txt"


def build_savings_timeline_artifact(
    timeline_rows: list[dict[str, Any]],
    view_name: str = "original",
) -> ArtifactFile:
    """The day-by-day values of one view, as CSV."""
    is_retail = view_name == "retail"
    return build_csv_artifact(
        filename=(
            FILENAME_SAVINGS_TIMELINE_RETAIL
            if is_retail
            else FILENAME_SAVINGS_TIMELINE
        ),
        description=(
            "Daily value in INR of the gold holding and of the INR savings "
            "balance, from the purchase date to the latest observation. "
            + (
                "Retail view: the gold was bought at the retail price and "
                "is valued at the original price."
                if is_retail
                else "Original view: gold bought and valued at the "
                "converted price."
            )
        ),
        column_names=[
            "date",
            "gold_price_per_gram",
            "gold_value",
            "inr_value",
        ],
        rows=timeline_rows,
    )


def build_savings_report_artifact(
    *,
    run_id: str,
    request_parameters: Mapping[str, Any],
    views: Mapping[str, Mapping[str, Any]],
    warnings: list[str],
    ai_overview: Mapping[str, Any] | None = None,
) -> ArtifactFile:
    """The text report of a lump-sum comparison."""
    lines: list[str] = [
        *build_report_title("SAVINGS COMPARISON REPORT"),
        f"Run ID: {run_id}",
        f"Report generated: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "REQUEST",
        "-------",
    ]
    append_mapping_lines(lines, request_parameters)

    for view_name, view in views.items():
        heading = f"{view_name.upper()} VIEW"
        lines += ["", heading, "=" * len(heading)]

        lines += ["", "SUMMARY", "-------"]
        append_mapping_lines(lines, view["summary"])

        lines += ["", "GOLD IN RUPEES VERSUS DOLLARS", "-----------------------------"]
        append_mapping_lines(lines, view["currency_effect"])

        lines += ["", "CALENDAR YEARS", "--------------"]
        for year_row in view["calendar_years"]:
            partial_note = " (partial year)" if year_row["is_partial_year"] else ""
            lines.append(
                f"{year_row['year']}{partial_note}: gold "
                f"{format_report_value(year_row['gold_change_pct'])}%, savings "
                f"{format_report_value(year_row['inr_savings_change_pct'])}%"
            )

        lines += ["", "ROLLING HOLDING PERIODS", "-----------------------"]
        if not view["holding_period_outcomes"]:
            lines.append("The selected range is shorter than every window.")
        for outcome in view["holding_period_outcomes"]:
            lines.append(f"{outcome['years']} years:")
            append_mapping_lines(
                lines,
                {name: value for name, value in outcome.items() if name != "years"},
                indent="  ",
            )

    lines += build_ai_overview_report_lines(ai_overview)

    lines += ["", "WARNINGS AND CAVEATS", "--------------------"]
    lines += [f"- {warning}" for warning in warnings]
    lines.append("")

    return {
        "filename": FILENAME_SAVINGS_REPORT,
        "media_type": TEXT_MEDIA_TYPE,
        "description": (
            "Inputs, then for the original and the retail view: results, "
            "calendar-year and rolling-window statistics. Caveats at the end."
        ),
        "row_count": None,
        "content": "\n".join(lines),
    }
