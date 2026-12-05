import asyncio
import json

import pytest

from main.api.analysis import analysis_event_stream as stream_module
from main.api.analysis.analysis_event_stream import (
    format_progress_event,
    format_server_sent_event,
    stream_analysis_events,
)
from main.core.errors.application_errors import MarketDataUnavailableError
from main.services.analysis.analysis_events import create_progress_event


def _parse(raw_events):
    parsed = []
    for raw in raw_events:
        name, data = raw.strip().split("\n", 1)
        parsed.append((name.removeprefix("event: "), json.loads(data.removeprefix("data: "))))
    return parsed


def _collect(**arguments):
    async def run():
        return [message async for message in stream_analysis_events(**arguments)]

    return _parse(asyncio.run(run()))


def test_event_format_is_event_line_then_json_data():
    assert format_server_sent_event("status", {"a": 1}) == 'event: status\ndata: {"a": 1}\n\n'


def test_a_progress_event_with_a_file_yields_status_then_artifact():
    event = create_progress_event("ARTIFACT", "Prepared a.csv", {"filename": "a.csv"})

    names = [name for name, _ in _parse(format_progress_event(event))]

    assert names == ["status", "artifact"]


def test_a_successful_run_streams_progress_artifacts_then_the_standard_success_response(synthetic_market, install_pipeline):
    install_pipeline()

    events = _collect(period="6mo", retail_charge_pct=15.0, model_id=None)
    names = [name for name, _ in events]

    assert names[0] == "status" and names[-1] == "final"
    assert "artifact" in names and "error" not in names
    final_body = events[-1][1]
    assert final_body["success"] is True and final_body["otherData"]["ai_overview"]["status"] == "generated"


def test_a_failed_run_streams_the_standard_error_response_with_partial_files(synthetic_market, install_pipeline, monkeypatch):
    install_pipeline()
    monkeypatch.setattr(
        "main.services.analysis.analysis_service.get_usd_inr_history",
        lambda **keywords: (_ for _ in ()).throw(RuntimeError("fx offline")),
    )

    events = _collect(period="6mo", retail_charge_pct=15.0, model_id=None)

    assert events[-1][0] == "error"
    error_body = events[-1][1]
    assert error_body["success"] is False and error_body["errors"][0]["code"] == "MARKET_DATA_UNAVAILABLE"
    assert error_body["otherData"]["metadata"]["file_count"] == 2


def test_an_unexpected_bug_never_leaks_through_the_stream(monkeypatch):
    def broken_run(*arguments, **keywords):
        raise RuntimeError("secret internal detail")

    monkeypatch.setattr(stream_module, "run_analysis", broken_run)

    events = _collect(period="6mo", retail_charge_pct=15.0, model_id=None)

    assert events[-1][0] == "error"
    assert "secret internal detail" not in json.dumps(events[-1][1])


def test_the_overview_switch_reaches_the_analysis(synthetic_market, monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)

    events = _collect(period="6mo", retail_charge_pct=15.0, model_id=None, ai_overview_enabled=False)

    assert events[-1][0] == "final"
    assert events[-1][1]["otherData"]["ai_overview"]["status"] == "skipped"
