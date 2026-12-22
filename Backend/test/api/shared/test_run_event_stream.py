import asyncio
import json

from main.api.shared.run_event_stream import (
    build_event_stream_response,
    format_progress_event,
    format_server_sent_event,
    stream_run_events,
)
from main.core.errors.application_errors import MarketDataUnavailableError
from main.services.shared.run_progress import create_progress_event


def _parse(raw_events):
    parsed = []
    for raw in raw_events:
        name, data = raw.strip().split("\n", 1)
        parsed.append((name.removeprefix("event: "), json.loads(data.removeprefix("data: "))))
    return parsed


def _collect(run_function):
    async def run():
        return [message async for message in stream_run_events(run_function, "Done.", "DONE")]

    return _parse(asyncio.run(run()))


def test_event_format_is_event_line_then_json_data():
    assert format_server_sent_event("status", {"a": 1}) == 'event: status\ndata: {"a": 1}\n\n'


def test_a_progress_event_with_a_file_yields_status_then_artifact():
    event = create_progress_event("ARTIFACT", "Prepared a.csv", {"filename": "a.csv"})

    assert [name for name, _ in _parse(format_progress_event(event))] == ["status", "artifact"]


def test_a_progress_event_without_a_file_yields_only_status():
    event = create_progress_event("STEP", "Working")

    assert [name for name, _ in _parse(format_progress_event(event))] == ["status"]


def test_a_successful_run_streams_progress_then_the_standard_success_response():
    def run(progress_handler):
        progress_handler(create_progress_event("START", "Begin"))
        progress_handler(create_progress_event("ARTIFACT", "Prepared a.csv", {"filename": "a.csv"}))
        return {"value": 42}

    events = _collect(run)

    assert [name for name, _ in events] == ["status", "status", "artifact", "final"]
    final_body = events[-1][1]
    assert final_body["success"] is True and final_body["otherData"] == {"value": 42}
    assert final_body["responseDetails"]["code"] == "DONE"


def test_a_failed_run_streams_the_standard_error_response_with_partial_files():
    def run(progress_handler):
        progress_handler(create_progress_event("STEP", "Downloading"))
        error = MarketDataUnavailableError("The market data could not be downloaded.")
        error.run_metadata = {"file_count": 1, "files": [{"filename": "a.csv"}]}
        raise error

    events = _collect(run)

    assert events[-1][0] == "error"
    error_body = events[-1][1]
    assert error_body["success"] is False and error_body["errors"][0]["code"] == "MARKET_DATA_UNAVAILABLE"
    assert error_body["otherData"]["metadata"]["file_count"] == 1


def test_an_unexpected_bug_never_leaks_through_the_stream():
    def run(progress_handler):
        raise RuntimeError("secret internal detail")

    events = _collect(run)

    assert events[-1][0] == "error"
    assert "secret internal detail" not in json.dumps(events[-1][1])
    assert events[-1][1]["responseDetails"]["code"] == "INTERNAL_SERVER_ERROR"


def test_the_response_is_an_uncached_event_stream():
    response = build_event_stream_response(lambda progress_handler: {}, "Done.", "DONE")

    assert response.media_type == "text/event-stream"
    assert response.headers["cache-control"] == "no-cache"
