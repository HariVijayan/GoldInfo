"""
Request logging middleware.

For every HTTP request it:

1. gives the request an id (a well-formed X-Request-ID from the caller is
   kept) and returns it in the X-Request-ID response header,
2. reads the body, refuses bodies above the configured limit with 413, and
   writes the INPUT line (method, path, query, sanitized body) to the system
   log before any work starts, so even invalid inputs are on record,
3. adds basic security headers to every response,
4. writes the RESPONSE line with status and duration, and stores one row in
   the audit database,
5. answers a bug nobody handled with the standard 500 response, so the
   caller always receives the response format and the request id.

It is a plain ASGI middleware, so streaming responses are not buffered.
"""

from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable
from urllib.parse import parse_qs

import anyio
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from main.core.errors.exception_handlers import describe_exception
from main.core.logging.audit_log_store import AuditLogStore, AuditRecord
from main.core.logging.request_context import (
    choose_request_id,
    reset_current_request_id,
    set_current_request_id,
)
from main.core.logging.sensitive_data import format_for_logging, sanitize_for_logging
from main.core.responses.api_response import build_error_json_response

logger = logging.getLogger("goldinfo.request")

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
    def __init__(
        self,
        app: ASGIApp,
        maximum_request_body_bytes: int,
        audit_log_store: AuditLogStore | None = None,
    ) -> None:
        self.app = app
        self._maximum_request_body_bytes = maximum_request_body_bytes
        self._audit_log_store = audit_log_store

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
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
        client_address = (scope.get("client") or ("unknown", 0))[0]
        user_agent = request_headers.get("user-agent", "")

        response_status = {"code": 500, "has_started": False}

        async def send_with_headers(message: Message) -> None:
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
                "INPUT %s %s client=%s inputs=%s",
                http_method,
                route_path,
                client_address,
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
            await self._write_audit_record(
                AuditRecord(
                    request_id=request_id,
                    occurred_at=datetime.now(timezone.utc).isoformat(
                        timespec="seconds"
                    ),
                    http_method=http_method,
                    route_path=route_path,
                    query_string=query_string,
                    client_address=client_address,
                    user_agent=user_agent,
                    request_inputs=request_inputs_text,
                    status_code=response_status["code"],
                    duration_ms=round(duration_ms, 1),
                )
            )
            reset_current_request_id(request_id_token)

    async def _read_body(self, receive: Receive) -> bytes:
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

    async def _write_audit_record(self, audit_record: AuditRecord) -> None:
        if self._audit_log_store is None:
            return
        try:
            await anyio.to_thread.run_sync(
                self._audit_log_store.record_request, audit_record
            )
        except Exception:  # noqa: BLE001 - auditing must never break a request
            logger.exception("Could not store the audit record")
