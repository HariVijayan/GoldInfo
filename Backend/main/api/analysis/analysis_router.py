"""Price analysis endpoints: the request body, one plain request and one live stream.
"""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict

from main.api.api_routes import ROUTE_ANALYZE, ROUTE_ANALYZE_STREAM
from main.api.shared.request_fields import (
    ai_overview_enabled_field,
    model_id_field,
    retail_charge_field,
)
from main.api.shared.run_event_stream import build_event_stream_response
from main.core.responses.api_response import build_success_json_response
from main.core.security.run_slots import acquire_run_slot
from main.services.analysis.analysis_service import SUPPORTED_HISTORY_PERIODS, run_analysis
from main.services.shared.run_progress import ProgressHandler


class AnalysisRequest(BaseModel):
    """The accepted body of a price analysis request; unknown keys are refused."""

    model_config = ConfigDict(extra="forbid")

    period: Literal[SUPPORTED_HISTORY_PERIODS]  # type: ignore[valid-type]

    # None selects the server default (APP_DEFAULT_MODEL).
    model: str | None = model_id_field()
    ai_overview_enabled: bool = ai_overview_enabled_field()

    retail_charge_pct: float = retail_charge_field()


router = APIRouter(tags=["analysis"])


ANALYSIS_MESSAGE = "Price analysis generated."


ANALYSIS_CODE = "ANALYSIS_GENERATED"


def _run_in_slot(*arguments) -> dict:
    """Run the price analysis while holding one of the server's run slots."""
    release_slot = acquire_run_slot()
    try:
        return _run(*arguments)
    finally:
        release_slot()


def _run(request: AnalysisRequest, progress_handler: ProgressHandler | None = None) -> dict:
    """Hand the request's values to the price analysis service."""
    return run_analysis(
        period=request.period,
        retail_charge_pct=request.retail_charge_pct,
        model_id=request.model,
        ai_overview_enabled=request.ai_overview_enabled,
        progress_handler=progress_handler,
    )


@router.post(ROUTE_ANALYZE)
def create_analysis(request: AnalysisRequest) -> JSONResponse:
    """Answer one price analysis request with the finished result."""
    return build_success_json_response(
        message=ANALYSIS_MESSAGE, code=ANALYSIS_CODE, other_data=_run_in_slot(request)
    )


@router.post(ROUTE_ANALYZE_STREAM)
async def create_analysis_stream(request: AnalysisRequest) -> StreamingResponse:
    """Stream the price analysis as server-sent events while it runs."""
    return build_event_stream_response(
        lambda progress_handler: _run(request, progress_handler), ANALYSIS_MESSAGE, ANALYSIS_CODE
    )
