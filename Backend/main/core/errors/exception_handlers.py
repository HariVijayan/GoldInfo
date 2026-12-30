"""
The single place where failures become responses.

Handlers are registered once on the application. Endpoints and services just
raise; they never build error responses themselves.

* ApplicationError         -> its own status code, message and error code
* RequestValidationError   -> 400 listing every invalid field
* HTTP errors (404, 405..) -> the same envelope
* anything else            -> 500 with a generic message and a request id.
                              The real exception and stack trace go to the
                              system log only.
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from main.core.errors.application_errors import ApplicationError
from main.core.logging.system_logging import get_current_request_id
from main.core.responses.api_response import (
    ErrorDetail,
    build_error_json_response,
    build_error_response,
    empty_run_metadata,
)

logger = logging.getLogger("app.errors")

INTERNAL_ERROR_CODE = "INTERNAL_SERVER_ERROR"
VALIDATION_ERROR_CODE = "REQUEST_VALIDATION_FAILED"

_HTTP_ERROR_CODES = {
    404: ("NOT_FOUND", "The requested address does not exist."),
    405: ("METHOD_NOT_ALLOWED", "That method is not allowed for this address."),
    413: ("REQUEST_TOO_LARGE", "The request is larger than the server accepts."),
}


def build_unexpected_error_message() -> str:
    """The message for a bug, pointing the caller at the request id."""
    return (
        "An unexpected server error occurred. "
        f"Quote reference {get_current_request_id()} when reporting it."
    )


def describe_exception(exc: Exception) -> tuple[int, dict[str, Any]]:
    """
    Status code and response body for any exception, and the log entry for it.

    Used by the HTTP handlers below and by the analysis event stream, so a
    failure looks the same however it reaches the caller.
    """

    if isinstance(exc, ApplicationError):
        log_method = logger.error if exc.http_status_code >= 500 else logger.warning
        log_method(
            "%s (%s, HTTP %s): %s",
            type(exc).__name__,
            exc.error_code,
            exc.http_status_code,
            exc.message,
            exc_info=exc if exc.http_status_code >= 500 and exc.__cause__ else None,
        )
        return (
            exc.http_status_code,
            build_error_response(
                message=exc.message,
                code=exc.error_code,
                errors=[
                    ErrorDetail(
                        code=exc.error_code, message=exc.message, field=exc.field
                    )
                ],
                other_data={"metadata": exc.run_metadata or empty_run_metadata()},
            ),
        )

    logger.error(
        "Unexpected %s: %s", type(exc).__name__, exc, exc_info=exc
    )
    message = build_unexpected_error_message()
    return 500, build_error_response(message=message, code=INTERNAL_ERROR_CODE)


def _validation_error_details(exc: RequestValidationError) -> list[ErrorDetail]:
    """Turn FastAPI's validation errors into the standard error list."""
    error_details: list[ErrorDetail] = []
    for validation_error in exc.errors():
        field_path = ".".join(
            str(path_part)
            for path_part in validation_error.get("loc", ())
            if path_part not in ("body", "query", "path")
        )
        error_details.append(
            ErrorDetail(
                code=VALIDATION_ERROR_CODE,
                message=str(validation_error.get("msg", "Invalid value.")),
                field=field_path or None,
            )
        )
    return error_details


async def handle_application_error(
    request: Request, exc: ApplicationError
) -> JSONResponse:
    """Answer an expected failure with its own status and message."""
    status_code, response_body = describe_exception(exc)
    return JSONResponse(status_code=status_code, content=jsonable_encoder(response_body))


async def handle_request_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Answer a malformed request with 400 and the problems found."""
    error_details = _validation_error_details(exc)
    problems = [
        f"{detail.field}: {detail.message}" if detail.field else detail.message
        for detail in error_details
    ]
    message = "Invalid request. " + "; ".join(problems)

    logger.warning("Invalid request on %s: %s", request.url.path, "; ".join(problems))
    return build_error_json_response(
        status_code=400,
        message=message,
        code=VALIDATION_ERROR_CODE,
        errors=error_details,
    )


async def handle_http_exception(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    """Answer errors such as 404 and 405 in the standard shape."""
    error_code, default_message = _HTTP_ERROR_CODES.get(
        exc.status_code, (f"HTTP_{exc.status_code}", "The request could not be served.")
    )
    logger.warning("HTTP %s on %s %s", exc.status_code, request.method, request.url.path)
    return build_error_json_response(
        status_code=exc.status_code, message=default_message, code=error_code
    )


async def handle_unexpected_exception(
    request: Request, exc: Exception
) -> JSONResponse:
    """Answer a bug with a generic 500, logging the details."""
    status_code, response_body = describe_exception(exc)
    return JSONResponse(status_code=status_code, content=jsonable_encoder(response_body))


def register_exception_handlers(application: FastAPI) -> None:
    """Attach every handler to the application."""
    application.add_exception_handler(ApplicationError, handle_application_error)
    application.add_exception_handler(
        RequestValidationError, handle_request_validation_error
    )
    application.add_exception_handler(StarletteHTTPException, handle_http_exception)
    application.add_exception_handler(Exception, handle_unexpected_exception)
