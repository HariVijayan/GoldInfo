from main.services.savings_monthly import monthly_artifacts as artifacts


def test_file_names_depend_on_the_view(monthly_run_result):
    view = monthly_run_result["views"]["original"]

    installments = artifacts.build_monthly_installments_artifact(view["installments"], "retail")
    timeline = artifacts.build_monthly_timeline_artifact(view["timeline"]["points"], "original")

    assert installments["filename"] == "savings_monthly_installments_retail.csv"
    assert timeline["filename"] == "savings_monthly_timeline.csv"
    assert installments["row_count"] == len(view["installments"])


def test_report_has_request_skipped_months_overview_and_caveats(monthly_run_result):
    report = artifacts.build_monthly_report_artifact(
        run_id="run-9", request_parameters=monthly_run_result["request"],
        views=monthly_run_result["views"], skipped_months=[{"month": "2026-11", "reason": "window_not_finished"}],
        warnings=["Keep in mind."], ai_overview={"status": "unavailable", "message": "Ollama is stopped."},
    )

    assert report["filename"] == "savings_monthly_report.txt"
    for expected in ("run-9", "2026-11", "Not generated: Ollama is stopped.", "Keep in mind."):
        assert expected in report["content"]


def test_real_run_files_come_in_the_documented_order(monthly_run_result):
    names = [f["filename"] for f in monthly_run_result["metadata"]["files"]]

    assert names == [
        "savings_monthly_installments.csv", "savings_monthly_installments_retail.csv",
        "savings_monthly_timeline.csv", "savings_monthly_timeline_retail.csv", "savings_monthly_report.txt",
    ]
    assert "Written by model: fake:1b" in monthly_run_result["metadata"]["files"][-1]["content"]
