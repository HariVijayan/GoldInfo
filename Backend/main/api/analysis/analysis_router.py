"""Historical analysis endpoints: one plain request, one live stream."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse

from main.api.analysis.analysis_event_stream import stream_analysis_events
from main.api.analysis.analysis_schemas import AnalysisRequest
from main.api.api_routes import ROUTE_ANALYZE, ROUTE_ANALYZE_STREAM
from main.core.responses.api_response import build_success_json_response
from main.services.analysis.analysis_service import run_analysis

router = APIRouter(tags=["analysis"])


@router.post(ROUTE_ANALYZE)
def create_analysis(request: AnalysisRequest) -> JSONResponse:
    result = run_analysis(
        period=request.period,
        retail_charge_pct=request.retail_charge_pct,
        model_id=request.model,
        ai_overview_enabled=request.ai_overview_enabled,
    )
    return build_success_json_response(
        message="Historical analysis generated.",
        code="ANALYSIS_GENERATED",
        other_data=result,
    )


@router.post(ROUTE_ANALYZE_STREAM)
async def create_analysis_stream(request: AnalysisRequest) -> StreamingResponse:
    return StreamingResponse(
        stream_analysis_events(
            request.period,
            request.retail_charge_pct,
            request.model,
            request.ai_overview_enabled,
        ),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )
