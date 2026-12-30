"""Run artifacts: the intermediate datasets and text reports produced during a
run, delivered inline in the API response so anyone can inspect the data
behind the statistics and the AI Overview.

This module holds what every feature shares: the file structure, CSV
building, report formatting helpers, the AI Overview section for reports, the
run metadata, and the artifacts for the market datasets themselves (gold in
dollars, the exchange rate, gold converted to rupees) which the Historical
analysis and the Forecast both start from. Each feature builds its other
files in its own *_artifacts module.
"""

from __future__ import annotations

import csv
from datetime import datetime
import io
from typing import Any, Mapping, TypedDict

from main.core.config.settings import get_settings
from main.services.shared.conversion import TROY_OUNCE_GRAMS
from main.services.shared.market_data import GoldHistory, UsdInrHistory


CSV_MEDIA_TYPE = "text/csv"


TEXT_MEDIA_TYPE = "text/plain"


NOT_AVAILABLE_TEXT = "not available"


class ArtifactFile(TypedDict):
    """A downloadable file delivered inside a response: name, type, description and content."""

    filename: str
    media_type: str
    description: str
    row_count: int | None
    content: str


def build_csv_artifact(
    *,
    filename: str,
    description: str,
    column_names: list[str],
    rows: list[dict[str, Any]],
) -> ArtifactFile:
    """Build a CSV file from rows."""
    buffer = io.StringIO()
    writer = csv.DictWriter(
        buffer,
        fieldnames=column_names,
        extrasaction="ignore",
        lineterminator="\n",
    )
    writer.writeheader()
    writer.writerows(rows)

    return {
        "filename": filename,
        "media_type": CSV_MEDIA_TYPE,
        "description": description,
        "row_count": len(rows),
        "content": buffer.getvalue(),
    }


def format_report_value(value: Any) -> str:
    """One value as written in a text report."""
    if value is None:
        return NOT_AVAILABLE_TEXT
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def append_mapping_lines(
    lines: list[str], values: Mapping[str, Any], indent: str = ""
) -> None:
    """Write nested values as indented report lines."""
    for name, value in values.items():
        if isinstance(value, Mapping):
            lines.append(f"{indent}{name}:")
            append_mapping_lines(lines, value, indent + "  ")
        else:
            lines.append(f"{indent}{name}: {format_report_value(value)}")


def build_ai_overview_report_lines(ai_overview: Mapping[str, Any] | None) -> list[str]:
    """
    The AI Overview section of a text report.

    Always present, so a report says plainly when no overview was written
    and why, instead of silently leaving the section out.
    """

    lines = ["", "AI OVERVIEW", "-----------"]

    if ai_overview is None:
        return lines + ["Not generated yet for this report.", ""]

    if ai_overview.get("status") == "skipped":
        return lines + ["Turned off for this run.", ""]

    if ai_overview.get("status") != "generated":
        return lines + [
            f"Not generated: {ai_overview.get('message') or 'no reason given'}",
            "",
        ]

    lines.append(f"Written by model: {ai_overview.get('model')}")
    for view_name, view_text in (ai_overview.get("views") or {}).items():
        lines += ["", f"{view_name.upper()} VIEW", str(view_text)]
    lines.append("")
    return lines


def build_report_title(report_name: str) -> list[str]:
    """The first two lines of a text report: "<PROJECT NAME> <REPORT NAME>" underlined."""

    title = f"{get_settings().project_name.upper()} {report_name}"
    return [title, "=" * len(title)]


def build_run_metadata(
    artifact_files: Mapping[str, ArtifactFile],
) -> dict[str, Any]:
    """Every artifact produced so far, in the order they were produced."""

    ordered_files = list(artifact_files.values())

    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "file_count": len(ordered_files),
        "files": ordered_files,
    }


FILENAME_GOLD_USD_PER_OUNCE = "gold_usd_per_ounce.csv"


FILENAME_GOLD_USD_PER_GRAM = "gold_usd_per_gram.csv"


FILENAME_USD_INR = "usd_inr.csv"


FILENAME_GOLD_INR_PER_OUNCE = "gold_inr_per_ounce.csv"


FILENAME_GOLD_INR_PER_GRAM = "gold_inr_per_gram.csv"


def build_gold_usd_per_ounce_artifact(gold_history: GoldHistory) -> ArtifactFile:
    """Gold in USD per troy ounce, as CSV."""
    return build_csv_artifact(
        filename=FILENAME_GOLD_USD_PER_OUNCE,
        description=(
            f"Gold closing price in USD per troy ounce "
            f"({gold_history['ticker']}), all retrieved dates, "
            "before alignment with USD/INR."
        ),
        column_names=["date", "gold_usd_per_ounce"],
        rows=[
            {
                "date": observation["date"],
                "gold_usd_per_ounce": observation["close"],
            }
            for observation in gold_history["observations"]
        ],
    )


def build_gold_usd_per_gram_artifact(gold_history: GoldHistory) -> ArtifactFile:
    """Gold in USD per gram, as CSV."""
    return build_csv_artifact(
        filename=FILENAME_GOLD_USD_PER_GRAM,
        description=(
            "Gold closing price in USD per gram, derived as USD per "
            f"troy ounce divided by {TROY_OUNCE_GRAMS} grams. Uses all "
            "retrieved gold dates."
        ),
        column_names=["date", "gold_usd_per_gram"],
        rows=[
            {
                "date": observation["date"],
                "gold_usd_per_gram": observation["close"] / TROY_OUNCE_GRAMS,
            }
            for observation in gold_history["observations"]
        ],
    )


def build_usd_inr_artifact(usd_inr_history: UsdInrHistory) -> ArtifactFile:
    """The USD/INR rate, as CSV."""
    return build_csv_artifact(
        filename=FILENAME_USD_INR,
        description=(
            f"USD/INR exchange rate ({usd_inr_history['ticker']}), "
            "expressed as INR per 1 USD, all retrieved dates, before "
            "alignment with gold."
        ),
        column_names=["date", "inr_per_usd"],
        rows=[
            {"date": observation["date"], "inr_per_usd": observation["close"]}
            for observation in usd_inr_history["observations"]
        ],
    )


def build_gold_inr_per_ounce_artifact(
    converted_data: Mapping[str, Any],
) -> ArtifactFile:
    """Gold in INR per troy ounce, as CSV."""
    return build_csv_artifact(
        filename=FILENAME_GOLD_INR_PER_OUNCE,
        description=(
            "Gold in INR per troy ounce on dates present in both source "
            "series (inner join, no interpolation). Shows the USD price "
            "and exchange rate used for each date."
        ),
        column_names=[
            "date",
            "gold_usd_per_ounce",
            "inr_per_usd",
            "gold_inr_per_ounce",
        ],
        rows=converted_data["gold_inr_per_ounce"],
    )


def build_gold_inr_per_gram_artifact(
    converted_data: Mapping[str, Any],
) -> ArtifactFile:
    """Gold in INR per gram, as CSV."""
    return build_csv_artifact(
        filename=FILENAME_GOLD_INR_PER_GRAM,
        description=(
            "Gold in INR per gram on aligned dates. This is the dataset "
            "the statistics in the analysis report are calculated from."
        ),
        column_names=["date", "gold_inr_per_ounce", "gold_inr_per_gram"],
        rows=converted_data["gold_inr_per_gram"],
    )
