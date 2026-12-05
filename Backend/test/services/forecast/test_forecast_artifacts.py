from main.services.forecast import forecast_artifacts as artifacts
from main.services.forecast.forecasting_models import INTERVAL_LEVEL


def test_the_report_holds_request_forecast_retail_overview_and_caveats(forecast_run_result):
    result = forecast_run_result
    report = artifacts.build_forecast_report_artifact(
        run_id=result["run_id"],
        request_parameters=result["request"],
        data_summary=result["data_summary"],
        end_of_horizon=result["forecast"]["end_of_horizon"],
        model_details=result["model"],
        warnings=["A caveat to remember."],
        retail_view=result["retail"],
        ai_overview={"status": "unavailable", "message": "Ollama is stopped."},
    )

    assert report["filename"] == artifacts.FILENAME_FORECAST_REPORT
    for expected in ("horizon_weeks", "Not generated: Ollama is stopped.", "A caveat to remember."):
        assert expected in report["content"]


def test_the_real_run_produced_every_forecast_file_in_order(forecast_run_result):
    names = [file["filename"] for file in forecast_run_result["metadata"]["files"]]

    assert names[:5] == [
        "gold_usd_per_ounce.csv", "gold_usd_per_gram.csv", "usd_inr.csv",
        "gold_inr_per_ounce.csv", "gold_inr_per_gram.csv",
    ]
    assert names[-1] == "forecast_report.txt" and len(names) == 9


def test_the_run_report_includes_the_written_overview(forecast_run_result):
    report = next(f for f in forecast_run_result["metadata"]["files"] if f["filename"] == "forecast_report.txt")

    assert "Written by model: fake:1b" in report["content"]


def test_forecast_points_artifact_has_a_row_per_step(forecast_run_result):
    points = forecast_run_result["forecast"]["points"]
    series_keys = ["gold_usd_per_ounce", "inr_per_usd", "gold_inr_per_gram"]

    artifact = artifacts.build_forecast_points_artifact(points, series_keys, INTERVAL_LEVEL, "weekly")

    assert artifact["row_count"] == len(points)
    assert artifact["content"].splitlines()[0].startswith("step,date")
