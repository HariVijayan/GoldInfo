"""
Every expected failure the application can report.

All of them derive from ApplicationError, so one global handler can turn
any of them into the standard error response. Each carries:

* a safe, human-readable message (never a stack trace),
* a stable machine-readable error code,
* the HTTP status code to answer with,
* run_metadata: the files produced before the failure, so the screen can
  still offer the intermediate data.

Anything that is NOT an ApplicationError is an unexpected bug. It is logged
with its stack trace and answered with a generic message.
"""

from __future__ import annotations

from typing import Any


class ApplicationError(Exception):
    """Base class for every expected failure."""

    default_error_code = "APPLICATION_ERROR"
    default_http_status_code = 500

    def __init__(
        self,
        message: str,
        http_status_code: int | None = None,
        *,
        error_code: str | None = None,
        field: str | None = None,
    ) -> None:
        """Keep the safe message, status, code and field of the failure."""
        super().__init__(message)
        self.message = message
        self.http_status_code = (
            http_status_code
            if http_status_code is not None
            else self.default_http_status_code
        )
        self.error_code = error_code or self.default_error_code
        self.field = field
        # Artifacts produced before the failure. Set by the service that failed.
        self.run_metadata: dict[str, Any] | None = None


# ---------------------------------------------------------------------------
# Input and data
# ---------------------------------------------------------------------------


class InputValidationError(ApplicationError):
    """A request value is outside what the application accepts."""

    default_error_code = "INPUT_VALIDATION_FAILED"
    default_http_status_code = 400


class MarketDataUnavailableError(ApplicationError):
    """Market data could not be downloaded and no saved copy exists."""

    default_error_code = "MARKET_DATA_UNAVAILABLE"
    default_http_status_code = 502


class DataProcessingError(ApplicationError):
    """Downloaded data could not be converted or analysed."""

    default_error_code = "DATA_PROCESSING_FAILED"
    default_http_status_code = 500


# ---------------------------------------------------------------------------
# Features
# ---------------------------------------------------------------------------


class AnalysisError(ApplicationError):
    """The Price analysis run could not be completed."""

    default_error_code = "ANALYSIS_FAILED"
    default_http_status_code = 502


class TrendAnalysisError(ApplicationError):
    """The Trend analysis run could not be completed."""

    default_error_code = "TREND_ANALYSIS_FAILED"
    default_http_status_code = 502


class ForecastError(ApplicationError):
    """The forecast could not be completed."""

    default_error_code = "FORECAST_FAILED"
    default_http_status_code = 502


class SavingsError(ApplicationError):
    """A savings comparison (lumpsum or monthly) could not be completed."""

    default_error_code = "SAVINGS_COMPARISON_FAILED"
    default_http_status_code = 502


# ---------------------------------------------------------------------------
# Language model
#
# These never decide whether a data request succeeds: the AI overview
# service turns them into an "unavailable" or "failed" overview instead.
# ---------------------------------------------------------------------------


class ModelPipelineError(ApplicationError):
    """Base class for every expected language-model failure."""

    default_error_code = "MODEL_REQUEST_FAILED"
    default_http_status_code = 502


class UnknownModelError(ModelPipelineError):
    """The requested model is invalid, not installed, or cannot chat."""

    default_error_code = "MODEL_NOT_FOUND"
    default_http_status_code = 400


class ModelProviderUnavailableError(ModelPipelineError):
    """The model provider could not be reached (Ollama is stopped)."""

    default_error_code = "MODEL_PROVIDER_UNAVAILABLE"
    default_http_status_code = 503


class InvalidModelResponseError(ModelPipelineError):
    """The provider answered, but the answer is unusable."""

    default_error_code = "MODEL_RESPONSE_INVALID"
    default_http_status_code = 502


class ServerBusyError(ApplicationError):
    """Every run slot is taken; the caller should retry shortly."""

    default_error_code = "SERVER_BUSY"
    default_http_status_code = 429
