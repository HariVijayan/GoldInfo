"""
Live delivery of a run as server-sent events, for every tab.

Events sent, in order:
  status    one per progress step: {type, message, timestamp}
  artifact  each file as soon as it is produced
  final     the standard success response holding the result, or
  error     the standard error response, if the run failed

The run happens in a worker thread; events are handed to the event loop
through a queue. Failures are described by the same function as every other
endpoint, so the stream never exposes internals.
"""

from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import AsyncGenerator
from typing import Any, Callable

from fastapi.encoders import jsonable_encoder
from fastapi.responses import StreamingResponse

from main.core.errors.exception_handlers import describe_exception
from main.core.responses.api_response import build_success_response
from main.core.security.run_slots import acquire_run_slot
from main.services.shared.run_progress import ProgressEvent, ProgressHandler

logger = logging.getLogger("app.stream")

QUEUE_POLL_SECONDS = 0.05

# A run, given the progress handler to report to, returns its result.
RunFunction = Callable[[ProgressHandler], dict[str, Any]]


def format_server_sent_event(event_name: str, data: dict[str, Any]) -> str:
    """Encode one event in the server-sent events wire format."""
    return f"event: {event_name}\ndata: {json.dumps(jsonable_encoder(data))}\n\n"


def format_progress_event(event: ProgressEvent) -> list[str]:
    """One status message, plus an artifact message when a file came with it."""

    messages = [
        format_server_sent_event(
            "status",
            {
                "type": event.type,
                "message": event.message,
                "timestamp": event.timestamp,
            },
        )
    ]
    if event.artifact is not None:
        messages.append(format_server_sent_event("artifact", event.artifact))
    return messages


async def stream_run_events(
    run_function: RunFunction,
    success_message: str,
    success_code: str,
) -> AsyncGenerator[str, None]:
    """Run in a worker thread and yield its progress, files and final answer."""
    event_loop = asyncio.get_running_loop()
    queue: asyncio.Queue[ProgressEvent] = asyncio.Queue()

    def handle_event(event: ProgressEvent) -> None:
        """Pass a progress event from the worker thread to the event loop."""
        # The run happens in a worker thread; hand events to the loop safely.
        event_loop.call_soon_threadsafe(queue.put_nowait, event)

    run_task = asyncio.create_task(asyncio.to_thread(run_function, handle_event))

    while True:
        while not queue.empty():
            for message in format_progress_event(queue.get_nowait()):
                yield message

        if run_task.done():
            break
        await asyncio.sleep(QUEUE_POLL_SECONDS)

    # Events that arrived between the last drain and completion.
    while not queue.empty():
        for message in format_progress_event(queue.get_nowait()):
            yield message

    try:
        result = run_task.result()
    except Exception as exc:  # noqa: BLE001 - described and reported, never leaked
        _, error_response = describe_exception(exc)
        yield format_server_sent_event("error", error_response)
    else:
        yield format_server_sent_event(
            "final",
            build_success_response(
                message=success_message,
                code=success_code,
                other_data=result,
            ),
        )


class _RunStreamingResponse(StreamingResponse):
    """Frees the run slot if the stream is dropped before the run ever starts."""

    def __init__(self, content: AsyncGenerator[str, None], on_close: Callable[[], None], **options: Any):
        """Remember what to call once the response is over."""
        super().__init__(content, **options)
        self._on_close = on_close

    async def __call__(self, scope, receive, send) -> None:
        """Send the stream, then always run the closing step."""
        try:
            await super().__call__(scope, receive, send)
        finally:
            self._on_close()


def build_event_stream_response(
    run_function: RunFunction,
    success_message: str,
    success_code: str,
) -> StreamingResponse:
    """Take a run slot and build the streaming response; raises ServerBusyError when full."""
    # Taken before the response starts, so a full server can still answer 429.
    release_slot = acquire_run_slot()
    has_started = False

    def run_and_release(progress_handler: ProgressHandler) -> dict[str, Any]:
        """Do the run and free its slot when the work ends."""
        try:
            return run_function(progress_handler)
        finally:
            release_slot()

    async def events() -> AsyncGenerator[str, None]:
        """Yield the stream's events and note that the run has started."""
        nonlocal has_started
        has_started = True
        async for message in stream_run_events(run_and_release, success_message, success_code):
            yield message

    def release_if_never_started() -> None:
        """Free the slot of a stream that was dropped before starting."""
        if not has_started:
            release_slot()

    return _RunStreamingResponse(
        events(),
        release_if_never_started,
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )
