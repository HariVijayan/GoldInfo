"""
The input validation layer. It runs before any endpoint code, for every API
route, and answers 400 for anything request_rules does not allow.
"""

from __future__ import annotations

import json
from typing import Any

from fastapi import Request

from main.api.validation.request_rules import REQUEST_RULES, RequestRules
from main.core.errors.application_errors import InputValidationError

def _refuse_constant(name: str) -> None:
    """Reject NaN and Infinity, which standard JSON does not allow."""
    raise ValueError(f"{name} is not allowed")


def _refuse_repeated_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject an object that names the same key twice."""
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("a key appears more than once")
    return dict(pairs)


def _read_body(body: bytes, rules: RequestRules) -> dict[str, Any]:
    """Parse the body into an object, or raise a validation error."""
    if not body:
        if rules.body_optional:
            return {}
        raise InputValidationError("Invalid request. A JSON body is required.")
    try:
        payload = json.loads(
            body, parse_constant=_refuse_constant, object_pairs_hook=_refuse_repeated_keys
        )
    except (ValueError, RecursionError) as exc:
        raise InputValidationError("Invalid request. The body is not valid JSON.") from exc
    # FastAPI reads an explicit null like an empty body.
    if payload is None and rules.body_optional:
        return {}
    if not isinstance(payload, dict):
        raise InputValidationError("Invalid request. The body must be a JSON object.")
    return payload


def validate_payload(payload: dict[str, Any], rules: RequestRules) -> None:
    """Raise InputValidationError naming every problem, or return quietly."""

    problems: list[tuple[str, str]] = [
        # The key is the caller's own text, so only the start of it is repeated back.
        (key[:40], "is not an accepted key")
        for key in payload
        if key not in rules.fields
    ]
    for name, field in rules.fields.items():
        if name not in payload:
            if field.required:
                problems.append((name, "is required"))
        elif payload[name] is None and field.nullable:
            continue
        elif complaint := field.check(payload[name]):
            problems.append((name, complaint))

    if not problems and rules.cross_check:
        problems = rules.cross_check(payload)
    if problems:
        details = "; ".join(f"{name}: {complaint}" for name, complaint in problems[:10])
        raise InputValidationError(f"Invalid request. {details}", field=problems[0][0])


async def validate_request(request: Request) -> None:
    """Router dependency: refuse a bad request before anything processes it."""

    route = request.scope.get("route")
    rules = REQUEST_RULES.get((request.method, getattr(route, "path", request.url.path)))
    if rules is None:
        raise InputValidationError("Invalid request. This request is not recognised.")
    if request.query_params:
        raise InputValidationError("Invalid request. Query parameters are not accepted.")
    body = await request.body()
    if not rules.fields and body:
        raise InputValidationError("Invalid request. A body is not accepted.")
    validate_payload(_read_body(body, rules), rules)
