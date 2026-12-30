"""Forecast endpoints: the request body, one plain request and one live stream.
"""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from main.api.api_routes import ROUTE_FORECAST, ROUTE_FORECAST_STREAM
from main.api.shared.request_fields import (
    ai_overview_enabled_field,
    model_id_field,
    retail_charge_field,
)
from main.api.shared.run_event_stream import build_event_stream_response
from main.core.responses.api_response import build_success_json_response
from main.core.security.run_slots import acquire_run_slot
from main.services.forecast.forecast_service import (
    DEFAULT_FORECAST_FREQUENCY,
    DEFAULT_FORECAST_HORIZON_WEEKS,
    MAXIMUM_FORECAST_HORIZON_WEEKS,
    run_forecast,
)
from main.services.shared.run_progress import ProgressHandler


class ForecastRequest(BaseModel):
    """The accepted body of a forecast request; unknown keys are refused."""

    model_config = ConfigDict(extra="forbid")

    horizon_weeks: int = Field(
        default=DEFAULT_FORECAST_HORIZON_WEEKS,
        ge=1,
        le=MAXIMUM_FORECAST_HORIZON_WEEKS,
    )
    frequency: Literal["daily", "weekly"] = DEFAULT_FORECAST_FREQUENCY
    retail_charge_pct: float = retail_charge_field()
    model: str | None = model_id_field()
    ai_overview_enabled: bool = ai_overview_enabled_field()


router = APIRouter(tags=["forecast"])


FORECAST_MESSAGE = "Forecast generated."


FORECAST_CODE = "FORECAST_GENERATED"


def _run_in_slot(*arguments) -> dict:
    """Run the forecast while holding one of the server's run slots."""
    release_slot = acquire_run_slot()
    try:
        return _run(*arguments)
    finally:
        release_slot()


def _run(request: ForecastRequest, progress_handler: ProgressHandler | None = None) -> dict:
    """Hand the request's values to the forecast service."""
    return run_forecast(
        horizon_weeks=request.horizon_weeks,
        frequency=request.frequency,
        retail_charge_pct=request.retail_charge_pct,
        model_id=request.model,
        ai_overview_enabled=request.ai_overview_enabled,
        progress_handler=progress_handler,
    )


@router.post(ROUTE_FORECAST)
def create_forecast(request: ForecastRequest | None = None) -> JSONResponse:
    """Answer one forecast request with the finished result."""
    return build_success_json_response(
        message=FORECAST_MESSAGE, code=FORECAST_CODE, other_data=_run_in_slot(request or ForecastRequest())
    )


@router.post(ROUTE_FORECAST_STREAM)
async def create_forecast_stream(request: ForecastRequest | None = None) -> StreamingResponse:
    """Stream the forecast as server-sent events while it runs."""
    forecast_request = request or ForecastRequest()
    return build_event_stream_response(
        lambda progress_handler: _run(forecast_request, progress_handler), FORECAST_MESSAGE, FORECAST_CODE
    )
