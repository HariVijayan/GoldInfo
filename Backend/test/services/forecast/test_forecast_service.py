import pytest

from main.core.errors.application_errors import (
    InputValidationError,
    MarketDataUnavailableError,
    ModelProviderUnavailableError,
)
from main.services.forecast.forecast_service import run_forecast


def test_result_contains_the_forecast_history_retail_and_overview(forecast_run_result):
    result = forecast_run_result

    assert result["forecast"]["horizon_weeks"] == 26 and result["forecast"]["frequency"] == "weekly"
    assert len(result["forecast"]["points"]) == 26
    assert set(result["forecast"]["end_of_horizon"]) == {"gold_usd_per_ounce", "inr_per_usd", "gold_inr_per_gram"}
    assert result["history"]["points"] and result["retail"]["multiplier"] == pytest.approx(1.15)
    assert result["ai_overview"]["status"] == "generated"
    assert "status" not in result  # the response envelope carries success or failure


def test_interval_brackets_the_forecast(forecast_run_result):
    for summary in forecast_run_result["forecast"]["end_of_horizon"].values():
        assert summary["lower"] < summary["forecast"] < summary["upper"]


def test_retail_path_is_the_original_path_times_the_multiplier(forecast_run_result):
    original = forecast_run_result["forecast"]["points"][-1]["gold_inr_per_gram"]
    retail = forecast_run_result["retail"]["forecast_points"][-1]["gold_inr_per_gram"]

    assert retail == pytest.approx(original * 1.15)


def test_forecast_is_returned_when_the_model_is_unavailable(synthetic_market, install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))

    result = run_forecast(horizon_weeks=4, frequency="weekly")

    assert len(result["forecast"]["points"]) == 4
    assert result["ai_overview"]["status"] == "unavailable"
    assert result["ai_overview"]["message"] == "Ollama is stopped."


def test_the_model_is_checked_after_the_forecast_is_built(synthetic_market, monkeypatch, install_pipeline):
    install_pipeline()
    order = []
    import main.core.llm.ai_overview_service as overview_service
    original_check = overview_service.check_llm_availability

    def recording_check(model_id):
        order.append(("model_check", len(synthetic_market)))
        return original_check(model_id)

    monkeypatch.setattr(overview_service, "check_llm_availability", recording_check)

    run_forecast(horizon_weeks=4, frequency="weekly")

    assert order and order[0][1] >= 2  # market data was already downloaded


@pytest.mark.parametrize(
    ("arguments", "field"),
    [({"horizon_weeks": 0}, "horizon_weeks"), ({"horizon_weeks": 10_000}, "horizon_weeks"),
     ({"frequency": "hourly"}, "frequency"), ({"retail_charge_pct": 500}, "retail_charge_pct")],
)
def test_invalid_inputs_are_rejected_before_any_download(synthetic_market, arguments, field):
    with pytest.raises(InputValidationError) as caught:
        run_forecast(**arguments)

    assert caught.value.field == field and synthetic_market == []


def test_market_data_failure_is_a_502_with_no_files(monkeypatch, install_pipeline):
    install_pipeline()
    monkeypatch.setattr(
        "main.services.forecast.forecast_service.get_gold_history",
        lambda **keywords: (_ for _ in ()).throw(RuntimeError("offline")),
    )

    with pytest.raises(MarketDataUnavailableError) as caught:
        run_forecast(horizon_weeks=4)

    assert caught.value.http_status_code == 502 and caught.value.run_metadata["file_count"] == 0


def test_turned_off_returns_the_forecast_without_checking_the_model(synthetic_market, monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)

    result = run_forecast(horizon_weeks=4, frequency="weekly", ai_overview_enabled=False)

    assert len(result["forecast"]["points"]) == 4
    assert result["ai_overview"]["status"] == "skipped"
    assert "Turned off for this run." in result["metadata"]["files"][-1]["content"]


def test_the_forecast_reports_live_progress_in_order(synthetic_market, install_pipeline):
    install_pipeline()
    events = []

    run_forecast(horizon_weeks=4, frequency="weekly", progress_handler=events.append)

    kinds = [event.type for event in events]
    messages = " | ".join(event.message for event in events)
    assert kinds[0] == "START" and kinds[-1] == "INFO"
    assert "Retrieving the maximum gold and USD/INR price history" in messages
    assert "Training the weekly forecasting models" in messages
    assert "Testing the method on past data" in messages
    assert kinds.count("ARTIFACT") == 9  # every file is announced as it is produced
    # processing finishes before the AI model is even checked
    assert max(i for i, kind in enumerate(kinds) if kind == "STEP") < kinds.index("MODEL")


def test_turned_off_the_forecast_reports_that_no_model_was_checked(synthetic_market, monkeypatch):
    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", lambda model_id: (_ for _ in ()).throw(AssertionError("no model check")))
    events = []

    run_forecast(horizon_weeks=4, ai_overview_enabled=False, progress_handler=events.append)

    assert not any(event.type == "MODEL" for event in events)
    assert any("turned off" in event.message for event in events)
