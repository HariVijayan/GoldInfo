from pydantic import ValidationError
import pytest

from main.api.forecast.forecast_router import ForecastRequest
from main.core.errors.application_errors import ModelProviderUnavailableError


def test_defaults_describe_a_standard_forecast():
    request = ForecastRequest()

    assert request.horizon_weeks == 52 and request.frequency == "weekly"
    assert request.retail_charge_pct == 15.0 and request.model is None


@pytest.mark.parametrize("bad", [{"horizon_weeks": 0}, {"horizon_weeks": 99999}, {"frequency": "hourly"}, {"unknown": 1}])
def test_invalid_requests_are_rejected(bad):
    with pytest.raises(ValidationError):
        ForecastRequest(**bad)


def test_the_ai_overview_switch_defaults_to_on_and_accepts_off():
    assert ForecastRequest().ai_overview_enabled is True
    assert ForecastRequest(ai_overview_enabled=False).ai_overview_enabled is False
    with pytest.raises(ValidationError):
        ForecastRequest(ai_overview_enabled="maybe")


def test_a_forecast_returns_statistics_and_the_overview(api_client):
    response = api_client.post("/api/forecast", json={"horizon_weeks": 4, "frequency": "weekly"})
    body = response.json()

    assert response.status_code == 200 and body["success"] is True
    assert body["responseDetails"]["code"] == "FORECAST_GENERATED"
    assert len(body["otherData"]["forecast"]["points"]) == 4
    assert body["otherData"]["ai_overview"]["status"] == "generated"


def test_an_empty_request_uses_the_defaults(api_client):
    body = api_client.post("/api/forecast", json={}).json()

    assert body["otherData"]["forecast"]["horizon_weeks"] == 52


def test_the_forecast_answers_even_when_the_model_is_down(api_client, install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))

    response = api_client.post("/api/forecast", json={"horizon_weeks": 4})
    body = response.json()

    assert response.status_code == 200 and body["success"] is True
    assert body["otherData"]["ai_overview"]["status"] == "unavailable"
    assert body["otherData"]["forecast"]["points"]


def test_invalid_input_uses_the_standard_error_format(api_client):
    response = api_client.post("/api/forecast", json={"horizon_weeks": 0})
    body = response.json()

    assert response.status_code == 422 and body["success"] is False
    assert body["errors"][0]["field"] == "horizon_weeks"


def _forbid_model(monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked when the overview is off")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)


def test_turned_off_the_forecast_is_delivered_without_a_model_check(api_client, monkeypatch):
    _forbid_model(monkeypatch)

    body = api_client.post("/api/forecast", json={"horizon_weeks": 4, "ai_overview_enabled": False}).json()

    assert body["success"] is True and body["otherData"]["forecast"]["points"]
    assert body["otherData"]["ai_overview"]["status"] == "skipped"


def test_the_stream_endpoint_sends_progress_files_and_the_final_response(api_client):
    response = api_client.post("/api/forecast/stream", json={"horizon_weeks": 4})

    assert response.status_code == 200 and response.headers["content-type"].startswith("text/event-stream")
    assert response.text.count("event: artifact") == 9
    assert "event: final" in response.text and "event: error" not in response.text
    assert "Training the weekly forecasting models" in response.text


def test_the_stream_reports_a_failure_in_the_standard_format(api_client):
    response = api_client.post("/api/forecast/stream", json={"horizon_weeks": 0})

    assert response.status_code == 422  # invalid input is refused before any stream starts
