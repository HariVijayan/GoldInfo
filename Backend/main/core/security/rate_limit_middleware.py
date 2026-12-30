"""
Per-caller request rate limiting, answering HTTP 429 when a limit is passed.

Each caller has two one-minute sliding windows: one for runs (POST requests,
which do the heavy work) and one for lookups (everything else). Counts live in
memory only, so they reset on restart and are not shared between processes.

The caller is the address of the connection. X-Forwarded-For is read only when
that address is a configured trusted proxy, because anyone can send the header.
"""

from __future__ import annotations

import logging
import math
import time
from collections import OrderedDict, deque

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send

from main.core.responses.api_response import build_error_json_response

logger = logging.getLogger("app.rate_limit")

WINDOW_SECONDS = 60.0
# Oldest callers are forgotten beyond this, so memory cannot grow without end.
MAXIMUM_TRACKED_CALLERS = 10_000
RATE_LIMITED_CODE = "RATE_LIMITED"


class RateLimitMiddleware:
    """Plain ASGI middleware, so streaming responses are not buffered."""

    def __init__(
        self,
        app: ASGIApp,
        runs_per_minute: int,
        lookups_per_minute: int,
        trusted_proxy_ips: tuple[str, ...] = (),
    ) -> None:
        """Keep the limits and start with no history."""

        self.app = app
        self._runs_per_minute = runs_per_minute
        self._lookups_per_minute = lookups_per_minute
        self._trusted_proxy_ips = frozenset(trusted_proxy_ips)
        self._request_times: OrderedDict[tuple[str, bool], deque[float]] = OrderedDict()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Pass the request on, or answer 429 with a Retry-After header."""

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        is_run = scope["method"] == "POST"
        retry_after_seconds = self._register_request(self._identify_caller(scope), is_run)
        if retry_after_seconds is None:
            await self.app(scope, receive, send)
            return

        logger.warning("Rate limit passed on %s %s", scope["method"], scope["path"])
        response = build_error_json_response(
            status_code=429,
            message="Too many requests. Please wait a minute and try again.",
            code=RATE_LIMITED_CODE,
        )
        response.headers["retry-after"] = str(retry_after_seconds)
        await response(scope, receive, send)

    def _identify_caller(self, scope: Scope) -> str:
        """The connection's address, or the forwarded one behind a trusted proxy."""

        peer_address = (scope.get("client") or ("unknown", 0))[0]
        if peer_address not in self._trusted_proxy_ips:
            return peer_address
        forwarded = Headers(scope=scope).get("x-forwarded-for", "")
        # Read from the right: entries further left were written by the caller.
        for address in reversed([part.strip() for part in forwarded.split(",")]):
            if address and address not in self._trusted_proxy_ips:
                return address[:64]
        return peer_address

    def _register_request(self, caller: str, is_run: bool) -> int | None:
        """Count the request. Returns the seconds to wait when it is over the limit."""

        now = time.monotonic()
        key = (caller, is_run)
        request_times = self._request_times.pop(key, None) or deque()
        self._request_times[key] = request_times  # most recently seen goes last
        while len(self._request_times) > MAXIMUM_TRACKED_CALLERS:
            self._request_times.popitem(last=False)

        while request_times and now - request_times[0] >= WINDOW_SECONDS:
            request_times.popleft()

        limit = self._runs_per_minute if is_run else self._lookups_per_minute
        if len(request_times) >= limit:
            return max(1, math.ceil(WINDOW_SECONDS - (now - request_times[0])))
        request_times.append(now)
        return None
