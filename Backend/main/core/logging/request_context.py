"""
The id of the request being served, available anywhere without passing it
around. The request logging middleware sets it; the system log formatter and
the response builders read it, so every log line and every response of one
request can be matched.
"""

from __future__ import annotations

import re
import uuid
from contextvars import ContextVar, Token

NO_REQUEST_ID = "-"

# What a caller-supplied X-Request-ID may look like. Anything else is replaced.
_ACCEPTED_REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{8,64}$")

_current_request_id: ContextVar[str] = ContextVar(
    "goldinfo_request_id", default=NO_REQUEST_ID
)


def generate_request_id() -> str:
    return uuid.uuid4().hex


def choose_request_id(caller_supplied_request_id: str | None) -> str:
    """Keep a well-formed id from the caller, otherwise make a new one."""

    if caller_supplied_request_id and _ACCEPTED_REQUEST_ID_PATTERN.match(
        caller_supplied_request_id
    ):
        return caller_supplied_request_id
    return generate_request_id()


def get_current_request_id() -> str:
    return _current_request_id.get()


def set_current_request_id(request_id: str) -> Token[str]:
    return _current_request_id.set(request_id)


def reset_current_request_id(token: Token[str]) -> None:
    _current_request_id.reset(token)
