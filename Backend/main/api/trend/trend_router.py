"""Trend analysis endpoints: the request body, one plain request and one live stream."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from main.api.api_routes import ROUTE_TREND, ROUTE_TREND_STREAM
from main.api.shared.request_fields import ai_overview_enabled_field, model_id_field
from main.api.shared.run_event_stream import build_event_stream_response
from main.core.responses.api_response import build_success_json_response
from main.services.analysis.analysis_service import SUPPORTED_HISTORY_PERIODS
from main.services.shared.run_progress import ProgressHandler
from main.services.trend.trend_service import (
    MAXIMUM_THRESHOLD_PCT,
    MINIMUM_THRESHOLD_PCT,
    run_trend_analysis,
)

TREND_MESSAGE = "Trend analysis generated."
TREND_CODE = "TREND_ANALYSIS_GENERATED"


class TrendRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    period: Literal[SUPPORTED_HISTORY_PERIODS]  # type: ignore[valid-type]
    # None selects the server default (APP_TREND_DEFAULT_THRESHOLD_PCT).
    threshold_pct: float | None = Field(
        default=None, ge=MINIMUM_THRESHOLD_PCT, le=MAXIMUM_THRESHOLD_PCT, allow_inf_nan=False
    )
    model: str | None = model_id_field()
    ai_overview_enabled: bool = ai_overview_enabled_field()


router = APIRouter(tags=["trend"])


def _run(request: TrendRequest, progress_handler: ProgressHandler | None = None) -> dict:
    return run_trend_analysis(
        period=request.period,
        threshold_pct=request.threshold_pct,
        model_id=request.model,
        ai_overview_enabled=request.ai_overview_enabled,
        progress_handler=progress_handler,
    )


@router.post(ROUTE_TREND)
def create_trend_analysis(request: TrendRequest) -> JSONResponse:
    return build_success_json_response(message=TREND_MESSAGE, code=TREND_CODE, other_data=_run(request))


@router.post(ROUTE_TREND_STREAM)
async def create_trend_analysis_stream(request: TrendRequest) -> StreamingResponse:
    return build_event_stream_response(
        lambda progress_handler: _run(request, progress_handler), TREND_MESSAGE, TREND_CODE
    )
