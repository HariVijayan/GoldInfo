from main.services.savings import savings_artifacts as artifacts


def test_timeline_artifacts_are_named_per_view(savings_run_result):
    rows = savings_run_result["views"]["original"]["timeline"]["points"]

    original = artifacts.build_savings_timeline_artifact(rows, "original")
    retail = artifacts.build_savings_timeline_artifact(rows, "retail")

    assert original["filename"] == "savings_timeline.csv"
    assert retail["filename"] == "savings_timeline_retail.csv"
    assert original["content"].splitlines()[0] == "date,gold_price_per_gram,gold_value,inr_value"
    assert original["row_count"] == len(rows) > 100


def test_report_has_request_views_overview_and_caveats(savings_run_result):
    report = artifacts.build_savings_report_artifact(
        run_id="run-1", request_parameters=savings_run_result["request"],
        views=savings_run_result["views"], warnings=["Remember this."],
        ai_overview={"status": "failed", "message": "The model timed out."},
    )

    assert report["filename"] == "savings_report.txt"
    for expected in ("run-1", "Not generated: The model timed out.", "Remember this."):
        assert expected in report["content"]


def test_the_real_run_listed_three_files_with_the_overview_in_the_report(savings_run_result):
    files = savings_run_result["metadata"]["files"]

    assert [f["filename"] for f in files] == ["savings_timeline.csv", "savings_timeline_retail.csv", "savings_report.txt"]
    assert "Written by model: fake:1b" in files[-1]["content"]
