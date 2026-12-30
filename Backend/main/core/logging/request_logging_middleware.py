"""Request logging middleware, and the redaction it uses.

For every HTTP request it:

1. gives the request an id (a well-formed X-Request-ID from the caller is
   kept) and returns it in the X-Request-ID response header,
2. reads the body, refuses bodies above the configured limit with 413, and
   writes the INPUT line (method, path, query, sanitized body) to the system
   log before any work starts, so even invalid inputs are on record,
3. adds basic security headers to every response,
4. writes the RESPONSE line with status and duration,
5. answers a bug nobody handled with the standard 500 response, so the
   caller always receives the response format and the request id.

Inputs are logged so that any result can be traced back to what was asked.
The caller's IP address is never logged.
Secrets must never reach a log file, long values must not flood it, and the
result must stay valid JSON-like data, which is what sanitize_for_logging is
for.

It is a plain ASGI middleware, so streaming responses are not buffered.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any, Awaitable, Callable
from urllib.parse import parse_qs

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from main.core.errors.exception_handlers import describe_exception
from main.core.logging.system_logging import (
    choose_request_id,
    reset_current_request_id,
    set_current_request_id,
)
from main.core.responses.api_response import build_error_json_response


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


# Far above the largest valid request; anything bigger is refused with 413.
MAXIMUM_REQUEST_BODY_BYTES = 4096


def is_sensitive_key(key_name: object) -> bool:
    """Whether a key's name suggests a secret."""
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


logger = logging.getLogger("app.request")


REQUEST_ID_HEADER_NAME = "x-request-id"


SECURITY_HEADERS = {
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "referrer-policy": "no-referrer",
}


NO_INPUT_TEXT = "-"


class RequestBodyTooLargeError(Exception):
    """The body exceeded the configured limit while it was being read."""


class RequestLoggingMiddleware:
    """Logs each request and response, assigns the request id, limits the body size and adds security headers."""

    def __init__(
        self,
        app: ASGIApp,
        maximum_request_body_bytes: int = MAXIMUM_REQUEST_BODY_BYTES,
    ) -> None:
        """Keep the application and the body size limit."""
        self.app = app
        self._maximum_request_body_bytes = maximum_request_body_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Handle one request from input log to response log."""
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_headers = Headers(scope=scope)
        request_id = choose_request_id(request_headers.get(REQUEST_ID_HEADER_NAME))
        request_id_token = set_current_request_id(request_id)
        started_at = time.perf_counter()
        http_method = scope["method"]
        route_path = scope["path"]
        query_string = scope.get("query_string", b"").decode("latin-1")

        response_status = {"code": 500, "has_started": False}

        async def send_with_headers(message: Message) -> None:
            """Add the request id and security headers to the response."""
            if message["type"] == "http.response.start":
                response_status["code"] = message["status"]
                response_status["has_started"] = True
                response_headers = MutableHeaders(scope=message)
                response_headers[REQUEST_ID_HEADER_NAME] = request_id
                for header_name, header_value in SECURITY_HEADERS.items():
                    response_headers.setdefault(header_name, header_value)
                response_headers.setdefault("cache-control", "no-store")
            await send(message)

        request_inputs_text = NO_INPUT_TEXT
        try:
            try:
                body_bytes = await self._read_body(receive)
            except RequestBodyTooLargeError:
                logger.warning(
                    "INPUT %s %s rejected: body larger than %d bytes",
                    http_method,
                    route_path,
                    self._maximum_request_body_bytes,
                )
                too_large_response = build_error_json_response(
                    status_code=413,
                    message="The request is larger than the server accepts.",
                    code="REQUEST_TOO_LARGE",
                )
                await too_large_response(scope, receive, send_with_headers)
                return

            request_inputs_text = self._describe_inputs(
                request_headers.get("content-type", ""), query_string, body_bytes
            )
            logger.info(
                "INPUT %s %s inputs=%s",
                http_method,
                route_path,
                request_inputs_text,
            )

            await self.app(
                scope, self._replay_body(body_bytes, receive), send_with_headers
            )

        except Exception as exc:
            # A bug nobody handled. Log it and still answer in the standard format.
            status_code, response_body = describe_exception(exc)
            if not response_status["has_started"]:
                response_status["code"] = status_code
                unexpected_response = JSONResponse(
                    status_code=status_code, content=jsonable_encoder(response_body)
                )
                await unexpected_response(scope, receive, send_with_headers)
        finally:
            duration_ms = (time.perf_counter() - started_at) * 1000
            logger.info(
                "RESPONSE %s %s status=%s duration_ms=%.1f",
                http_method,
                route_path,
                response_status["code"],
                duration_ms,
            )
            reset_current_request_id(request_id_token)

    async def _read_body(self, receive: Receive) -> bytes:
        """Read the whole body, stopping once it is too large."""
        body_chunks: list[bytes] = []
        total_bytes = 0

        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                break
            chunk = message.get("body", b"")
            total_bytes += len(chunk)
            if total_bytes > self._maximum_request_body_bytes:
                raise RequestBodyTooLargeError
            body_chunks.append(chunk)
            if not message.get("more_body", False):
                break

        return b"".join(body_chunks)

    @staticmethod
    def _replay_body(
        body_bytes: bytes, original_receive: Receive
    ) -> Callable[[], Awaitable[Message]]:
        """
        Hands the already-read body to the application, once.

        Later calls go to the real receive channel: streaming responses use
        it to notice that the client disconnected, so answering
        "disconnected" ourselves would cut every stream short.
        """

        has_sent_body = False

        async def replay() -> Message:
            """Give the already read body to the application, then defer to the connection."""
            nonlocal has_sent_body
            if not has_sent_body:
                has_sent_body = True
                return {"type": "http.request", "body": body_bytes, "more_body": False}
            return await original_receive()

        return replay

    @staticmethod
    def _describe_inputs(
        content_type: str, query_string: str, body_bytes: bytes
    ) -> str:
        """Build the sanitized text of the query and body for the log."""
        described_inputs: dict[str, Any] = {}

        if query_string:
            described_inputs["query"] = {
                name: values[0] if len(values) == 1 else values
                for name, values in parse_qs(query_string).items()
            }

        if body_bytes:
            if "json" in content_type.lower():
                try:
                    described_inputs["body"] = json.loads(body_bytes)
                except (ValueError, UnicodeDecodeError):
                    described_inputs["body"] = (
                        f"(unreadable JSON, {len(body_bytes)} bytes)"
                    )
            else:
                described_inputs["body"] = f"(non-JSON body, {len(body_bytes)} bytes)"

        if not described_inputs:
            return NO_INPUT_TEXT
        return format_for_logging(sanitize_for_logging(described_inputs))
