"""
Makes request inputs safe to write to a log.

Inputs are logged so that any result can be traced back to what was asked.
Secrets must never reach a log file, long values must not flood it, and the
result must stay valid JSON-like data.
"""

from __future__ import annotations

import json
from typing import Any

REDACTED_TEXT = "***redacted***"

SENSITIVE_KEY_FRAGMENTS = (
    "password",
    "passwd",
    "secret",
    "token",
    "authorization",
    "api_key",
    "apikey",
    "cookie",
    "credential",
)

MAXIMUM_STRING_CHARACTERS = 500
MAXIMUM_LIST_ITEMS = 50
MAXIMUM_DEPTH = 6


def is_sensitive_key(key_name: object) -> bool:
    lowered_key = str(key_name).lower()
    return any(fragment in lowered_key for fragment in SENSITIVE_KEY_FRAGMENTS)


def sanitize_for_logging(value: Any, depth: int = 0) -> Any:
    """Redact secrets and shorten anything large. Never raises."""

    if depth > MAXIMUM_DEPTH:
        return "...(nested too deeply)"

    if isinstance(value, dict):
        return {
            str(key): (
                REDACTED_TEXT
                if is_sensitive_key(key)
                else sanitize_for_logging(item, depth + 1)
            )
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        shortened_items = [
            sanitize_for_logging(item, depth + 1)
            for item in value[:MAXIMUM_LIST_ITEMS]
        ]
        if len(value) > MAXIMUM_LIST_ITEMS:
            shortened_items.append(f"...({len(value) - MAXIMUM_LIST_ITEMS} more)")
        return shortened_items

    if isinstance(value, str):
        if len(value) > MAXIMUM_STRING_CHARACTERS:
            return f"{value[:MAXIMUM_STRING_CHARACTERS]}...({len(value)} characters)"
        return value

    if value is None or isinstance(value, (bool, int, float)):
        return value

    return str(value)[:MAXIMUM_STRING_CHARACTERS]


def format_for_logging(value: Any) -> str:
    """Compact single-line text of the sanitized value."""

    try:
        return json.dumps(
            sanitize_for_logging(value), separators=(",", ":"), ensure_ascii=False
        )
    except (TypeError, ValueError):
        return REDACTED_TEXT
