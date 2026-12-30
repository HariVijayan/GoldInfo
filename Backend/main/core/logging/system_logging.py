"""System log, and the id of the request being served.

The system log is the operational record of the server. Everything under the
"app" logger name is written to systemlog.txt (and to the console). The file
rotates by size and keeps a fixed number of old files, so it can never fill
the disk. Every line carries the request id, so all lines of one request can
be found with a single search. The log holds startup, warnings, failures,
timings, and the inputs of every request.

The request id lives in a context variable, so it is available anywhere
without being passed around: the request logging middleware sets it, and the
log formatter and the response builders read it.
"""

from __future__ import annotations

from contextvars import ContextVar, Token
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import re
import sys
import uuid

from main.core.config.settings import Settings


NO_REQUEST_ID = "-"


# What a caller-supplied X-Request-ID may look like. Anything else is replaced.
_ACCEPTED_REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{8,64}$")


_current_request_id: ContextVar[str] = ContextVar(
    "app_request_id", default=NO_REQUEST_ID
)


def generate_request_id() -> str:
    """Make a new request id."""
    return uuid.uuid4().hex


def choose_request_id(caller_supplied_request_id: str | None) -> str:
    """Keep a well-formed id from the caller, otherwise make a new one."""

    if caller_supplied_request_id and _ACCEPTED_REQUEST_ID_PATTERN.match(
        caller_supplied_request_id
    ):
        return caller_supplied_request_id
    return generate_request_id()


def get_current_request_id() -> str:
    """The id of the request being served."""
    return _current_request_id.get()


def set_current_request_id(request_id: str) -> Token[str]:
    """Bind an id to the current request."""
    return _current_request_id.set(request_id)


def reset_current_request_id(token: Token[str]) -> None:
    """Restore the id that was bound before."""
    _current_request_id.reset(token)


ROOT_LOGGER_NAME = "app"


LOG_LINE_FORMAT = (
    "%(asctime)s | %(levelname)-8s | %(name)s | req=%(request_id)s | %(message)s"
)


_FILE_HANDLER_MARKER = "_app_system_file_handler"


_CONSOLE_HANDLER_MARKER = "_app_console_handler"


class RequestIdFilter(logging.Filter):
    """Adds the current request id to every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        """Stamp the record with the request id."""
        record.request_id = get_current_request_id()
        return True


def _remove_app_handlers(root_logger: logging.Logger) -> None:
    """Detach and close the handlers this module added."""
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
    _remove_app_handlers(root_logger)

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
    """Close the log handlers."""
    _remove_app_handlers(logging.getLogger(ROOT_LOGGER_NAME))
