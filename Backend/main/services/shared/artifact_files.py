"""
Run artifacts: the intermediate datasets and text reports produced during a
run, delivered inline in the API response so anyone can inspect the data
behind the statistics and the AI Overview.

This module holds what every feature shares: the file structure, CSV
building, report formatting helpers, the AI Overview section for reports,
and the run metadata. Each feature builds its own files in its own
*_artifacts module.
"""

from __future__ import annotations

import csv
import io
from datetime import datetime
from typing import Any, Mapping, TypedDict

CSV_MEDIA_TYPE = "text/csv"
TEXT_MEDIA_TYPE = "text/plain"

NOT_AVAILABLE_TEXT = "not available"


class ArtifactFile(TypedDict):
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
    if value is None:
        return NOT_AVAILABLE_TEXT
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def append_mapping_lines(
    lines: list[str], values: Mapping[str, Any], indent: str = ""
) -> None:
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
