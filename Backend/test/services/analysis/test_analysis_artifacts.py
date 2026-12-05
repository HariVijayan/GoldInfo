from main.services.analysis import analysis_artifacts as artifacts

RETAIL = {
    "gold_inr_per_ounce": [{"date": "2026-01-02", "gold_usd_per_ounce": 2000.0, "inr_per_usd": 80.0, "gold_inr_per_ounce": 184000.0}],
    "gold_inr_per_gram": [{"date": "2026-01-02", "gold_inr_per_ounce": 184000.0, "gold_inr_per_gram": 5915.6}],
}
DATASET = {"name": "Gold INR per gram", "source": "s", "ticker": "GC=F", "unit": "INR/gram",
           "first_observation_date": "2026-01-02", "last_observation_date": "2026-01-02", "observation_count": 1}


def test_retail_dataset_artifacts_name_the_charge():
    ounce = artifacts.build_gold_inr_per_ounce_retail_artifact(RETAIL, 15)
    gram = artifacts.build_gold_inr_per_gram_retail_artifact(RETAIL, 12.5)

    assert ounce["filename"] == artifacts.FILENAME_GOLD_INR_PER_OUNCE_RETAIL
    assert "15 percent" in ounce["description"] and "12.5 percent" in gram["description"]
    assert gram["content"].splitlines()[1] == "2026-01-02,184000.0,5915.6"


def _report(ai_overview, buying_signal=None):
    return artifacts.build_analysis_report_artifact(
        run_id="run-1", run_started_at="2026-01-02T10:00:00",
        request_parameters={"period": "1y", "requested_model": None},
        analysis={"latest_price": 5000.0}, dataset_metadata={"gram": DATASET},
        retail_charge_pct=15, retail_analysis={"latest_price": 5750.0},
        retail_dataset_metadata={"gram": DATASET}, ai_overview=ai_overview, buying_signal=buying_signal,
    )


def test_report_contains_request_statistics_and_retail_view():
    report = _report(None)

    assert report["filename"] == "analysis.txt" and report["media_type"] == "text/plain"
    for expected in ("Run ID: run-1", "period: 1y", "requested_model: not available",
                     "latest_price: 5000.0000", "RETAIL VIEW", "5750.0000", "Not generated yet"):
        assert expected in report["content"]


def test_report_includes_the_overview_when_generated():
    report = _report({"status": "generated", "model": "m:1b", "views": {"original": "Plain text", "retail": "Retail text"}})

    assert "Written by model: m:1b" in report["content"] and "Retail text" in report["content"]


def test_report_says_why_there_is_no_overview():
    report = _report({"status": "unavailable", "message": "Ollama is stopped."})

    assert "Not generated: Ollama is stopped." in report["content"]


def test_report_lists_the_buying_signal_windows():
    signal = {"windows": [{"window": "1W", "rating": "Good", "difference_pct": -1.2, "average_price": 5100.0, "observation_count": 4}]}

    content = _report(None, signal)["content"]

    assert "BUYING SIGNAL" in content and "1W: Good (difference -1.20%, average 5100.00, 4 observations)" in content


def test_report_says_when_the_overview_was_turned_off():
    assert "Turned off for this run." in _report({"status": "skipped"})["content"]


def test_report_without_a_buying_signal_has_no_such_section():
    assert "BUYING SIGNAL" not in _report(None)["content"]
