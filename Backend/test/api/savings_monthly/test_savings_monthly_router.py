from main.core.errors.application_errors import ModelProviderUnavailableError


def test_monthly_comparison_returns_both_views_and_the_overview(api_client):
    body = api_client.post("/api/savings/monthly", json={"start_date": "2018-01-01"}).json()

    assert body["success"] is True and body["responseDetails"]["code"] == "MONTHLY_SAVINGS_COMPARISON_GENERATED"
    assert set(body["otherData"]["views"]) == {"original", "retail"}
    assert body["otherData"]["ai_overview"]["status"] == "generated"


def test_monthly_comparison_answers_without_a_model(api_client, install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))

    body = api_client.post("/api/savings/monthly", json={"start_date": "2018-01-01"}).json()

    assert body["success"] is True and body["otherData"]["ai_overview"]["status"] == "unavailable"


def test_an_invalid_buy_rule_is_a_422(api_client):
    response = api_client.post("/api/savings/monthly", json={"buy_rule": "random"})

    assert response.status_code == 422 and response.json()["errors"][0]["field"] == "buy_rule"

def _forbid_model(monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked when the overview is off")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)


def test_turned_off_the_comparison_is_delivered_without_a_model_check(api_client, monkeypatch):
    _forbid_model(monkeypatch)

    body = api_client.post("/api/savings/monthly", json={"start_date": "2018-01-01", "ai_overview_enabled": False}).json()

    assert body["success"] is True and body["otherData"]["ai_overview"]["status"] == "skipped"
