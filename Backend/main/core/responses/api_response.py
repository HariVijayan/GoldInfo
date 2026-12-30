"""
The one response format every endpoint uses, success or failure.

    {
      "success": true,
      "responseDetails": {
        "message": "Forecast generated.",
        "code": "FORECAST_GENERATED",
        "requestId": "9f2c...",
        "timestamp": "2026-11-22T10:15:30+00:00"
      },
      "otherData": { ...the feature's payload... },
      "errors": []
    }

On failure "success" is false, "errors" lists code, message and (when one
input is to blame) field, and "otherData" holds only what is still useful,
for example the metadata of files produced before the failure.

The frontend reads this shape in exactly one place (api/httpClient.ts).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from main.core.logging.system_logging import get_current_request_id

RESPONSE_CODE_SUCCESS = "SUCCESS"


@dataclass(frozen=True)
class ErrorDetail:
    """One problem in an error response: a code, a message and the field it concerns."""

    code: str
    message: str
    field: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """The problem as plain data."""
        error_detail: dict[str, Any] = {"code": self.code, "message": self.message}
        if self.field:
            error_detail["field"] = self.field
        return error_detail


def empty_run_metadata() -> dict[str, Any]:
    """Metadata for a failure that produced no files."""
    return {"file_count": 0, "files": []}


def _build_response_details(message: str, code: str) -> dict[str, Any]:
    """The message, code, time and request id of every response."""
    return {
        "message": message,
        "code": code,
        "requestId": get_current_request_id(),
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def build_success_response(
    message: str,
    other_data: dict[str, Any] | None = None,
    code: str = RESPONSE_CODE_SUCCESS,
) -> dict[str, Any]:
    """The standard success body."""
    return {
        "success": True,
        "responseDetails": _build_response_details(message, code),
        "otherData": other_data if other_data is not None else {},
        "errors": [],
    }


def build_error_response(
    message: str,
    code: str,
    errors: list[ErrorDetail] | None = None,
    other_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """The standard error body."""
    error_details = errors if errors else [ErrorDetail(code=code, message=message)]

    return {
        "success": False,
        "responseDetails": _build_response_details(message, code),
        "otherData": (
            other_data if other_data is not None else {"metadata": empty_run_metadata()}
        ),
        "errors": [error_detail.to_dict() for error_detail in error_details],
    }


def build_success_json_response(
    message: str,
    other_data: dict[str, Any] | None = None,
    code: str = RESPONSE_CODE_SUCCESS,
    status_code: int = 200,
) -> JSONResponse:
    """The success body as an HTTP response."""
    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(build_success_response(message, other_data, code)),
    )


def build_error_json_response(
    status_code: int,
    message: str,
    code: str,
    errors: list[ErrorDetail] | None = None,
    other_data: dict[str, Any] | None = None,
) -> JSONResponse:
    """The error body as an HTTP response."""
    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(
            build_error_response(message, code, errors, other_data)
        ),
    )
