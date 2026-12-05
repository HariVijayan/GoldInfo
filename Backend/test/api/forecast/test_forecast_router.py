from main.core.errors.application_errors import ModelProviderUnavailableError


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
