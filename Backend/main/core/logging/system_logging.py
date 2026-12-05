"""
System log: the operational record of the server.

Everything under the "goldinfo" logger name is written to systemlog.txt (and
to the console). The file rotates by size and keeps a fixed number of old
files, so it can never fill the disk. Every line carries the request id, so
all lines of one request can be found with a single search.

This is the *operational* log: startup, warnings, failures, timings, and the
inputs of every request. The per-request audit trail that can be queried
later lives in the audit database (audit_log_store.py).
"""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from main.core.config.settings import Settings
from main.core.logging.request_context import get_current_request_id

ROOT_LOGGER_NAME = "goldinfo"

LOG_LINE_FORMAT = (
    "%(asctime)s | %(levelname)-8s | %(name)s | req=%(request_id)s | %(message)s"
)

_FILE_HANDLER_MARKER = "_goldinfo_system_file_handler"
_CONSOLE_HANDLER_MARKER = "_goldinfo_console_handler"


class RequestIdFilter(logging.Filter):
    """Adds the current request id to every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = get_current_request_id()
        return True


def _remove_goldinfo_handlers(root_logger: logging.Logger) -> None:
    for existing_handler in list(root_logger.handlers):
        if getattr(existing_handler, _FILE_HANDLER_MARKER, False) or getattr(
            existing_handler, _CONSOLE_HANDLER_MARKER, False
        ):
            root_logger.removeHandler(existing_handler)
            existing_handler.close()


def configure_system_logging(settings: Settings) -> Path | None:
    """
    Attach the rotating file handler and the console handler.

    Safe to call more than once: earlier handlers are replaced, not
    duplicated. Returns the log file path, or None when the file could not
    be opened (logging then continues on the console only, because a
    read-only disk must not stop the server).
    """

    root_logger = logging.getLogger(ROOT_LOGGER_NAME)
    root_logger.setLevel(settings.log_level)
    root_logger.propagate = False
    _remove_goldinfo_handlers(root_logger)

    formatter = logging.Formatter(LOG_LINE_FORMAT)
    request_id_filter = RequestIdFilter()

    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(request_id_filter)
    setattr(console_handler, _CONSOLE_HANDLER_MARKER, True)
    root_logger.addHandler(console_handler)

    log_file_path: Path | None = settings.system_log_path
    try:
        settings.log_directory.mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            log_file_path,
            maxBytes=settings.log_file_maximum_bytes,
            backupCount=settings.log_file_backup_count,
            encoding="utf-8",
        )
    except OSError as exc:
        root_logger.warning(
            "Could not open %s (%s). Logging to the console only.",
            settings.system_log_path,
            exc,
        )
        return None

    file_handler.setFormatter(formatter)
    file_handler.addFilter(request_id_filter)
    setattr(file_handler, _FILE_HANDLER_MARKER, True)
    root_logger.addHandler(file_handler)
    return log_file_path


def shutdown_system_logging() -> None:
    _remove_goldinfo_handlers(logging.getLogger(ROOT_LOGGER_NAME))
