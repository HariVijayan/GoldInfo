"""
Progress events of a Historical analysis run.

The live endpoint streams them to the screen as "Agent progress"; the plain
endpoint ignores them. Event types: START, STEP, SUCCESS, MODEL, WARNING,
ARTIFACT, INFO.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable


@dataclass
class ProgressEvent:
    type: str
    message: str
    timestamp: str
    artifact: dict[str, Any] | None = None


ProgressHandler = Callable[[ProgressEvent], None]


def create_progress_event(
    event_type: str,
    message: str,
    artifact: dict[str, Any] | None = None,
) -> ProgressEvent:
    return ProgressEvent(
        type=event_type,
        message=message,
        timestamp=datetime.now().isoformat(timespec="seconds"),
        artifact=artifact,
    )
