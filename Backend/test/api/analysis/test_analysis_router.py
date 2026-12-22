from pydantic import ValidationError
import pytest

from main.api.analysis.analysis_router import AnalysisRequest
from main.core.errors.application_errors import ModelProviderUnavailableError


def test_a_period_is_required_and_other_fields_default():
    request = AnalysisRequest(period="1y")

    assert request.retail_charge_pct == 15.0 and request.model is None
    with pytest.raises(ValidationError):
        AnalysisRequest()


@pytest.mark.parametrize("bad", [{"period": "forever"}, {"period": "1y", "goal": "anything"}, {"period": "1y", "model": "bad name"}])
def test_invalid_requests_are_rejected(bad):
    with pytest.raises(ValidationError):
        AnalysisRequest(**bad)


def test_the_ai_overview_switch_defaults_to_on_and_accepts_off():
    assert AnalysisRequest(period="1y").ai_overview_enabled is True
    assert AnalysisRequest(period="1y", ai_overview_enabled=False).ai_overview_enabled is False
    with pytest.raises(ValidationError):
        AnalysisRequest(period="1y", ai_overview_enabled="maybe")


def test_the_plain_endpoint_returns_statistics_and_the_overview(api_client):
    response = api_client.post("/api/analyze", json={"period": "6mo"})
    body = response.json()

    assert response.status_code == 200 and body["responseDetails"]["code"] == "ANALYSIS_GENERATED"
    assert body["otherData"]["analysis"]["unit"] == "INR/gram"
    assert body["otherData"]["ai_overview"]["views"]["retail"]


def test_the_plain_endpoint_answers_without_a_model(api_client, install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))

    body = api_client.post("/api/analyze", json={"period": "6mo"}).json()

    assert body["success"] is True and body["otherData"]["ai_overview"]["status"] == "unavailable"


def test_an_unsupported_period_is_a_422_before_any_work(api_client, synthetic_market):
    response = api_client.post("/api/analyze", json={"period": "bogus"})

    assert response.status_code == 422 and synthetic_market == []


def test_the_stream_endpoint_is_server_sent_events(api_client):
    response = api_client.post("/api/analyze/stream", json={"period": "6mo"})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert "event: final" in response.text


def _forbid_model(monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked when the overview is off")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)


def test_turned_off_the_plain_endpoint_skips_the_model(api_client, monkeypatch):
    _forbid_model(monkeypatch)

    body = api_client.post("/api/analyze", json={"period": "6mo", "ai_overview_enabled": False}).json()

    assert body["success"] is True and body["otherData"]["ai_overview"]["status"] == "skipped"
    assert body["otherData"]["buying_signal"]["windows"]


def test_turned_off_the_stream_skips_the_model_and_still_sends_the_result(api_client, monkeypatch):
    _forbid_model(monkeypatch)

    response = api_client.post("/api/analyze/stream", json={"period": "6mo", "ai_overview_enabled": False})

    assert "event: final" in response.text and "event: error" not in response.text
    assert "AI Overview is turned off" in response.text


def test_the_stream_carries_the_buying_signal_with_its_benchmarks(api_client):
    response = api_client.post("/api/analyze/stream", json={"period": "1y"})
    final_line = next(line for line in response.text.splitlines() if '"success": true' in line)
    result = __import__("json").loads(final_line.removeprefix("data: "))["otherData"]

    assert result["buying_signal"]["benchmarks"]["best_pct"] == 10.0
    assert result["buying_signal"]["headline"]["window"] == "1Y"
