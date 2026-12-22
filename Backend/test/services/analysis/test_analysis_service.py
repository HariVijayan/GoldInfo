import pytest

from main.core.errors.application_errors import (
    ApplicationError,
    InputValidationError,
    MarketDataUnavailableError,
)
from main.core.errors.application_errors import ModelProviderUnavailableError
from main.services.analysis.analysis_service import SUPPORTED_HISTORY_PERIODS, run_analysis


def test_result_has_statistics_both_views_overview_and_files(analysis_run_result):
    result = analysis_run_result

    assert result["analysis"]["unit"] == "INR/gram"
    assert result["retail"]["analysis"]["latest_price"] == pytest.approx(
        result["analysis"]["latest_price"] * 1.15
    )
    assert result["ai_overview"]["status"] == "generated"
    assert set(result["ai_overview"]["views"]) == {"original", "retail"}
    assert result["request"]["period"] == "1y"
    assert "interpretation" not in result and "goal" not in result["request"]
    assert result["request"]["ai_overview_enabled"] is True


def test_artifacts_are_listed_in_production_order(analysis_run_result):
    names = [file["filename"] for file in analysis_run_result["metadata"]["files"]]

    assert names == [
        "gold_usd_per_ounce.csv", "gold_usd_per_gram.csv", "usd_inr.csv",
        "gold_inr_per_ounce.csv", "gold_inr_per_gram.csv",
        "gold_inr_per_ounce_retail.csv", "gold_inr_per_gram_retail.csv", "analysis.txt",
    ]


def test_the_report_contains_the_written_overview(analysis_run_result):
    report = next(f for f in analysis_run_result["metadata"]["files"] if f["filename"] == "analysis.txt")

    assert "Written by model: fake:1b" in report["content"]


def test_processing_comes_before_the_model_check(synthetic_market, install_pipeline):
    install_pipeline()
    order = []

    def handler(event):
        order.append(event.type)

    run_analysis("6mo", progress_handler=handler)

    assert order[0] == "START"
    last_processing_step = max(index for index, kind in enumerate(order) if kind == "STEP")
    assert last_processing_step < order.index("MODEL")
    assert order[-1] == "INFO"


def test_statistics_are_returned_when_the_model_is_unavailable(synthetic_market, install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))
    events = []

    result = run_analysis("6mo", progress_handler=events.append)

    assert result["analysis"]["latest_price"] > 0
    assert result["ai_overview"]["status"] == "unavailable"
    assert result["ai_overview"]["message"] == "Ollama is stopped."
    assert any(event.type == "WARNING" and "skipped" in event.message for event in events)
    report = next(f for f in result["metadata"]["files"] if f["filename"] == "analysis.txt")
    assert "Not generated: Ollama is stopped." in report["content"]


def test_a_model_failure_still_returns_the_statistics(synthetic_market, install_pipeline):
    install_pipeline(error=RuntimeError("model crashed"))

    result = run_analysis("6mo")

    assert result["ai_overview"]["status"] == "failed"
    assert result["analysis"]["observation_count"] > 0


@pytest.mark.parametrize("bad_period", ["bogus", "1d", "", "1y; drop"])
def test_unsupported_periods_are_rejected_before_any_download(synthetic_market, bad_period):
    with pytest.raises(InputValidationError) as caught:
        run_analysis(bad_period)

    assert caught.value.field == "period" and synthetic_market == []


def test_an_invalid_retail_charge_is_rejected(synthetic_market):
    with pytest.raises(InputValidationError) as caught:
        run_analysis("1y", retail_charge_pct=150)

    assert caught.value.field == "retail_charge_pct"


def test_market_data_failure_carries_the_files_produced_so_far(synthetic_market, install_pipeline, monkeypatch):
    install_pipeline()

    def failing_fx_history(**keywords):
        raise RuntimeError("fx offline")

    monkeypatch.setattr("main.services.analysis.analysis_service.get_usd_inr_history", failing_fx_history)

    with pytest.raises(MarketDataUnavailableError) as caught:
        run_analysis("6mo")

    produced = [file["filename"] for file in caught.value.run_metadata["files"]]
    assert produced == ["gold_usd_per_ounce.csv", "gold_usd_per_gram.csv"]
    assert caught.value.http_status_code == 502


def test_an_unexpected_bug_becomes_a_safe_analysis_error(synthetic_market, install_pipeline, monkeypatch):
    install_pipeline()

    def broken_conversion(*arguments, **keywords):
        raise KeyError("internal-detail")

    monkeypatch.setattr("main.services.analysis.analysis_service.convert_gold_history", broken_conversion)

    with pytest.raises(ApplicationError) as caught:
        run_analysis("6mo")

    assert "internal-detail" not in caught.value.message
    assert caught.value.run_metadata["file_count"] == 3


def test_every_supported_period_is_a_plain_string():
    assert "max" in SUPPORTED_HISTORY_PERIODS and all(isinstance(p, str) for p in SUPPORTED_HISTORY_PERIODS)


def test_result_carries_the_buying_signal_for_both_views(analysis_run_result):
    original = analysis_run_result["buying_signal"]
    retail = analysis_run_result["retail"]["buying_signal"]

    assert original["headline"]["window"] == "1Y" and original["rating_scale"][0] == "Best"
    assert [w["rating"] for w in original["windows"]] == [w["rating"] for w in retail["windows"]]
    assert retail["current_price"] == pytest.approx(original["current_price"] * 1.15)


def test_the_report_lists_the_buying_signal(analysis_run_result):
    report = next(f for f in analysis_run_result["metadata"]["files"] if f["filename"] == "analysis.txt")

    assert "BUYING SIGNAL" in report["content"] and "1Y:" in report["content"]


def test_turned_off_returns_the_statistics_without_checking_the_model(synthetic_market, monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)
    events = []

    result = run_analysis("6mo", ai_overview_enabled=False, progress_handler=events.append)

    assert result["analysis"]["latest_price"] > 0 and result["buying_signal"]["windows"]
    assert result["ai_overview"]["status"] == "skipped"
    assert result["request"]["ai_overview_enabled"] is False
    assert not any(event.type == "MODEL" for event in events)
    assert any("turned off" in event.message for event in events)
    report = next(f for f in result["metadata"]["files"] if f["filename"] == "analysis.txt")
    assert "Turned off for this run." in report["content"]


def test_the_result_carries_the_default_benchmarks_for_the_screen(analysis_run_result):
    for signal in (analysis_run_result["buying_signal"], analysis_run_result["retail"]["buying_signal"]):
        assert signal["benchmarks"] == {"best_pct": 10.0, "good_pct": 3.0, "bad_pct": 3.0, "terrible_pct": 10.0}


def test_the_buying_signal_never_reaches_the_model(synthetic_market, install_pipeline):
    pipeline = install_pipeline()

    run_analysis("1y")

    sent_text = " ".join(message["content"] for message in pipeline.received_messages[0])
    assert "Terrible" not in sent_text and "buying signal" not in sent_text.lower()


def test_the_run_reports_a_start_and_a_finish(synthetic_market, install_pipeline):
    install_pipeline()
    events = []

    run_analysis("6mo", progress_handler=events.append)

    assert events[0].type == "START" and events[0].message.startswith("Historical analysis started")
    assert events[-1].type == "INFO" and events[-1].message == "Analysis completed."
