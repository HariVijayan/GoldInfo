from main.services.shared.artifact_files import (
    append_mapping_lines,
    build_ai_overview_report_lines,
    build_csv_artifact,
    build_run_metadata,
    format_report_value,
)


def test_csv_artifact_has_header_rows_and_counts():
    artifact = build_csv_artifact(
        filename="a.csv", description="d", column_names=["date", "value"],
        rows=[{"date": "2026-01-01", "value": 1.5, "extra": "dropped"}],
    )

    assert artifact["content"] == "date,value\n2026-01-01,1.5\n"
    assert (artifact["row_count"], artifact["media_type"]) == (1, "text/csv")


def test_report_values_are_formatted_for_reading():
    assert format_report_value(None) == "not available"
    assert format_report_value(1.23456789) == "1.2346"
    assert format_report_value("text") == "text" and format_report_value(3) == "3"


def test_mapping_lines_are_indented_for_nested_mappings():
    lines: list[str] = []

    append_mapping_lines(lines, {"a": 1, "b": {"c": 2.0}})

    assert lines == ["a: 1", "b:", "  c: 2.0000"]


def test_overview_section_shows_generated_text():
    lines = build_ai_overview_report_lines(
        {"status": "generated", "model": "m:1b", "views": {"original": "Text A", "retail": "Text B"}}
    )

    assert "AI OVERVIEW" in lines and "Written by model: m:1b" in lines
    assert "ORIGINAL VIEW" in lines and "Text B" in lines


def test_overview_section_explains_when_there_is_no_overview():
    unavailable = build_ai_overview_report_lines({"status": "unavailable", "message": "Ollama stopped."})
    pending = build_ai_overview_report_lines(None)

    assert "Not generated: Ollama stopped." in unavailable
    assert "Not generated yet for this report." in pending


def test_overview_section_says_when_it_was_turned_off():
    assert "Turned off for this run." in build_ai_overview_report_lines({"status": "skipped"})


def test_run_metadata_lists_files_in_production_order():
    files = {"b.csv": {"filename": "b.csv"}, "a.csv": {"filename": "a.csv"}}

    metadata = build_run_metadata(files)

    assert metadata["file_count"] == 2
    assert [file["filename"] for file in metadata["files"]] == ["b.csv", "a.csv"]
    assert "generated_at" in metadata
