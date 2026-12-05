from main.core.errors.application_errors import ModelProviderUnavailableError


def test_data_range_endpoint(api_client):
    body = api_client.get("/api/savings/data-range").json()

    assert body["success"] is True and body["responseDetails"]["code"] == "DATA_RANGE_READ"
    assert body["otherData"]["earliest_date"] < body["otherData"]["latest_date"]


def test_comparison_returns_both_views_and_the_overview(api_client):
    body = api_client.post("/api/savings", json={"start_date": "2018-01-01"}).json()

    assert body["success"] is True and set(body["otherData"]["views"]) == {"original", "retail"}
    assert body["otherData"]["ai_overview"]["status"] == "generated"


def test_comparison_answers_without_a_model(api_client, install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))

    body = api_client.post("/api/savings", json={"start_date": "2018-01-01"}).json()

    assert body["success"] is True and body["otherData"]["ai_overview"]["status"] == "unavailable"


def test_a_start_date_after_the_data_is_a_422_naming_the_field(api_client):
    response = api_client.post("/api/savings", json={"start_date": "2030-01-01"})
    body = response.json()

    assert response.status_code == 422 and body["errors"][0]["field"] == "start_date"

def _forbid_model(monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked when the overview is off")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)


def test_turned_off_the_comparison_is_delivered_without_a_model_check(api_client, monkeypatch):
    _forbid_model(monkeypatch)

    body = api_client.post("/api/savings", json={"start_date": "2018-01-01", "ai_overview_enabled": False}).json()

    assert body["success"] is True and body["otherData"]["ai_overview"]["status"] == "skipped"
