"""
Live delivery of a Historical analysis run as server-sent events.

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
from typing import Any

from fastapi.encoders import jsonable_encoder

from main.core.errors.exception_handlers import describe_exception
from main.core.responses.api_response import build_success_response
from main.services.analysis.analysis_events import ProgressEvent
from main.services.analysis.analysis_service import run_analysis

logger = logging.getLogger("goldinfo.analysis.stream")

QUEUE_POLL_SECONDS = 0.05


def format_server_sent_event(event_name: str, data: dict[str, Any]) -> str:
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


async def stream_analysis_events(
    period: str,
    retail_charge_pct: float,
    model_id: str | None,
    ai_overview_enabled: bool = True,
) -> AsyncGenerator[str, None]:
    event_loop = asyncio.get_running_loop()
    queue: asyncio.Queue[ProgressEvent] = asyncio.Queue()

    def handle_event(event: ProgressEvent) -> None:
        # The analysis runs in a worker thread; hand events to the loop safely.
        event_loop.call_soon_threadsafe(queue.put_nowait, event)

    analysis_task = asyncio.create_task(
        asyncio.to_thread(
            run_analysis,
            period,
            retail_charge_pct,
            model_id,
            handle_event,
            ai_overview_enabled,
        )
    )

    try:
        while True:
            while not queue.empty():
                for message in format_progress_event(queue.get_nowait()):
                    yield message

            if analysis_task.done():
                break
            await asyncio.sleep(QUEUE_POLL_SECONDS)

        # Events that arrived between the last drain and completion.
        while not queue.empty():
            for message in format_progress_event(queue.get_nowait()):
                yield message

        try:
            result = analysis_task.result()
        except Exception as exc:  # noqa: BLE001 - described and reported, never leaked
            _, error_response = describe_exception(exc)
            yield format_server_sent_event("error", error_response)
        else:
            yield format_server_sent_event(
                "final",
                build_success_response(
                    message="Historical analysis generated.",
                    code="ANALYSIS_GENERATED",
                    other_data=result,
                ),
            )
    finally:
        if not analysis_task.done():
            analysis_task.cancel()
