"""
Progress of a run, shown live on screen as "Agent progress".

Every tab (Price analysis, Forecast, both Savings comparisons) reports
what it is doing as it works: each step, each file produced, and the AI
Overview steps. The live endpoints stream these events to the browser; the
plain endpoints ignore them. Each event is also written to the system log,
tagged with the run id.

Event types: START, STEP, SUCCESS, MODEL, WARNING, ARTIFACT, INFO.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable

from main.services.shared.artifact_files import ArtifactFile, build_run_metadata

logger = logging.getLogger("app.run")


@dataclass
class ProgressEvent:
    """One step of a run as the screen shows it, optionally carrying a file."""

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
    """Build a timestamped progress event."""
    return ProgressEvent(
        type=event_type,
        message=message,
        timestamp=datetime.now().isoformat(timespec="seconds"),
        artifact=artifact,
    )


class RunProgress:
    """Reports the steps of one run and collects the files it produces."""

    def __init__(self, run_id: str, progress_handler: ProgressHandler | None = None) -> None:
        """Start collecting the steps and files of one run."""
        self.run_id = run_id
        self._progress_handler = progress_handler
        # Every artifact produced so far, in the order it was produced.
        self.artifact_files: dict[str, ArtifactFile] = {}

    def emit(
        self,
        event_type: str,
        message: str,
        artifact: ArtifactFile | None = None,
    ) -> None:
        """Log a step and pass it to the listener."""
        logger.info("run=%s %s %s", self.run_id, event_type, message)
        if self._progress_handler is None:
            return
        try:
            self._progress_handler(
                create_progress_event(event_type, message, dict(artifact) if artifact else None)
            )
        except Exception:  # noqa: BLE001 - a listener must not break the run
            logger.exception("run=%s progress listener failed", self.run_id)

    def keep(self, artifact: ArtifactFile, message: str | None = None) -> None:
        """Store a produced file (replacing an earlier one of the same name) and report it."""

        self.artifact_files[artifact["filename"]] = artifact
        row_count = artifact["row_count"]
        default_message = (
            f"Prepared {artifact['filename']} ({row_count} rows)"
            if row_count is not None
            else f"Prepared {artifact['filename']}"
        )
        self.emit("ARTIFACT", message or default_message, artifact)

    def metadata(self) -> dict[str, Any]:
        """The files produced so far."""
        return build_run_metadata(self.artifact_files)
