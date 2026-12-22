from datetime import date

from pydantic import ValidationError
import pytest

from main.api.savings.savings_router import SavingsRequest
from main.core.errors.application_errors import ModelProviderUnavailableError


def test_defaults_and_date_parsing():
    request = SavingsRequest(start_date="2015-01-01")

    assert request.start_date == date(2015, 1, 1)
    assert request.gold_grams == 1.0 and request.inr_savings_amount is None
    assert request.compounding == "quarterly" and request.retail_charge_pct == 15.0


@pytest.mark.parametrize(
    "bad",
    [{"gold_grams": 0}, {"gold_grams": float("inf")}, {"inr_savings_amount": -1}, {"annual_interest_rate_pct": 999},
     {"compounding": "daily"}, {"start_date": "not-a-date"}, {"extra": 1}],
)
def test_invalid_requests_are_rejected(bad):
    with pytest.raises(ValidationError):
        SavingsRequest(**bad)


def test_the_ai_overview_switch_defaults_to_on_and_accepts_off():
    assert SavingsRequest().ai_overview_enabled is True
    assert SavingsRequest(ai_overview_enabled=False).ai_overview_enabled is False
    with pytest.raises(ValidationError):
        SavingsRequest(ai_overview_enabled="maybe")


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


def test_the_stream_endpoint_sends_progress_files_and_the_final_response(api_client):
    response = api_client.post("/api/savings/stream", json={"start_date": "2018-01-01"})

    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.text.count("event: artifact") == 3
    assert "event: final" in response.text and "Valuing the gold and the savings account" in response.text


def test_a_stream_that_fails_inside_the_run_ends_with_an_error_event(api_client):
    response = api_client.post("/api/savings/stream", json={"start_date": "2030-01-01"})
    body_events = [line for line in response.text.splitlines() if line.startswith("event:")]

    assert body_events[-1] == "event: error" and "event: final" not in response.text
    assert "after the latest available data" in response.text
