"""Trend analysis endpoints: the request body, one plain request and one live stream."""

from __future__ import annotations

from datetime import date
from typing import Literal

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from main.api.api_routes import ROUTE_TREND, ROUTE_TREND_STREAM
from main.api.shared.request_fields import ai_overview_enabled_field, model_id_field
from main.api.shared.run_event_stream import build_event_stream_response
from main.core.responses.api_response import build_success_json_response
from main.core.security.run_slots import acquire_run_slot
from main.services.analysis.analysis_service import SUPPORTED_HISTORY_PERIODS
from main.services.shared.run_progress import ProgressHandler
from main.core.config.settings import MAXIMUM_TREND_LIMIT
from main.services.trend.trend_service import (
    MAXIMUM_THRESHOLD_PCT,
    MINIMUM_THRESHOLD_PCT,
    SELECTION_LARGEST,
    SUPPORTED_SELECTIONS,
    run_trend_analysis,
)

TREND_MESSAGE = "Trend analysis generated."
TREND_CODE = "TREND_ANALYSIS_GENERATED"


class TrendRequest(BaseModel):
    """The accepted body of a trend analysis request; unknown keys are refused."""

    model_config = ConfigDict(extra="forbid")

    # Send a period, or a start and/or end date. An empty date means oldest or latest.
    period: Literal[SUPPORTED_HISTORY_PERIODS] | None = None  # type: ignore[valid-type]
    start_date: date | None = None
    end_date: date | None = None
    # None selects the server defaults.
    spike_threshold_pct: float | None = Field(default=None, ge=MINIMUM_THRESHOLD_PCT, le=MAXIMUM_THRESHOLD_PCT, allow_inf_nan=False)
    fall_threshold_pct: float | None = Field(default=None, ge=MINIMUM_THRESHOLD_PCT, le=MAXIMUM_THRESHOLD_PCT, allow_inf_nan=False)
    selection: Literal[SUPPORTED_SELECTIONS] = SELECTION_LARGEST  # type: ignore[valid-type]
    limit: int | None = Field(default=None, ge=1, le=MAXIMUM_TREND_LIMIT)
    model: str | None = model_id_field()
    ai_overview_enabled: bool = ai_overview_enabled_field()


router = APIRouter(tags=["trend"])


def _run_in_slot(*arguments) -> dict:
    """Run the trend analysis while holding one of the server's run slots."""
    release_slot = acquire_run_slot()
    try:
        return _run(*arguments)
    finally:
        release_slot()


def _run(request: TrendRequest, progress_handler: ProgressHandler | None = None) -> dict:
    """Hand the request's values to the trend analysis service."""
    return run_trend_analysis(
        **request.model_dump(exclude={"model"}),
        model_id=request.model,
        progress_handler=progress_handler,
    )


@router.post(ROUTE_TREND)
def create_trend_analysis(request: TrendRequest) -> JSONResponse:
    """Answer one trend analysis request with the finished result."""
    return build_success_json_response(message=TREND_MESSAGE, code=TREND_CODE, other_data=_run_in_slot(request))


@router.post(ROUTE_TREND_STREAM)
async def create_trend_analysis_stream(request: TrendRequest) -> StreamingResponse:
    """Stream the trend analysis as server-sent events while it runs."""
    return build_event_stream_response(
        lambda progress_handler: _run(request, progress_handler), TREND_MESSAGE, TREND_CODE
    )
