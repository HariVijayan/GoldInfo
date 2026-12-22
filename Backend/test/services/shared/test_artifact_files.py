from main.services.shared import artifact_files as artifacts
from main.services.shared.artifact_files import (
    append_mapping_lines,
    build_ai_overview_report_lines,
    build_csv_artifact,
    build_run_metadata,
    format_report_value,
)
from main.services.shared.conversion import TROY_OUNCE_GRAMS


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


GOLD = {"ticker": "GC=F", "source": "s", "latest_observation_date": "2026-01-05",
        "observations": [{"date": "2026-01-02", "close": 3110.34768}, {"date": "2026-01-05", "close": 3200.0}]}


FX = {"ticker": "INR=X", "source": "s", "latest_observation_date": "2026-01-05",
      "observations": [{"date": "2026-01-02", "close": 80.0}]}


CONVERTED = {
    "gold_inr_per_ounce": [{"date": "2026-01-02", "gold_usd_per_ounce": 2000.0, "inr_per_usd": 80.0, "gold_inr_per_ounce": 160000.0}],
    "gold_inr_per_gram": [{"date": "2026-01-02", "gold_inr_per_ounce": 160000.0, "gold_inr_per_gram": 5144.0}],
}


def test_gold_artifacts_list_every_observation():
    ounce = artifacts.build_gold_usd_per_ounce_artifact(GOLD)
    gram = artifacts.build_gold_usd_per_gram_artifact(GOLD)

    assert ounce["filename"] == artifacts.FILENAME_GOLD_USD_PER_OUNCE and ounce["row_count"] == 2
    assert gram["content"].splitlines()[1] == f"2026-01-02,{3110.34768 / TROY_OUNCE_GRAMS}"


def test_exchange_rate_artifact():
    artifact = artifacts.build_usd_inr_artifact(FX)

    assert artifact["content"] == "date,inr_per_usd\n2026-01-02,80.0\n"


def test_converted_artifacts_keep_their_columns():
    ounce = artifacts.build_gold_inr_per_ounce_artifact(CONVERTED)
    gram = artifacts.build_gold_inr_per_gram_artifact(CONVERTED)

    assert ounce["content"].splitlines()[0] == "date,gold_usd_per_ounce,inr_per_usd,gold_inr_per_ounce"
    assert gram["filename"] == artifacts.FILENAME_GOLD_INR_PER_GRAM
    assert gram["content"].splitlines()[1] == "2026-01-02,160000.0,5144.0"


def test_report_title_uses_the_project_name_and_is_underlined(monkeypatch):
    from main.core.config.settings import reset_settings_cache

    assert artifacts.build_report_title("FORECAST REPORT") == ["GOLD TRENDS FORECAST REPORT", "=" * 27]

    monkeypatch.setenv("APP_PROJECT_NAME", "Bullion Watch")
    reset_settings_cache()

    title, underline = artifacts.build_report_title("ANALYSIS REPORT")
    assert title == "BULLION WATCH ANALYSIS REPORT" and underline == "=" * len(title)
