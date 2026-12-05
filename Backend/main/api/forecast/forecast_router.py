"""Forecast endpoint. Validation is the schema's job, the work is the service's."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from main.api.api_routes import ROUTE_FORECAST
from main.api.forecast.forecast_schemas import ForecastRequest
from main.core.responses.api_response import build_success_json_response
from main.services.forecast.forecast_service import run_forecast

router = APIRouter(tags=["forecast"])


@router.post(ROUTE_FORECAST)
def create_forecast(request: ForecastRequest | None = None) -> JSONResponse:
    forecast_request = request or ForecastRequest()

    result = run_forecast(
        horizon_weeks=forecast_request.horizon_weeks,
        frequency=forecast_request.frequency,
        retail_charge_pct=forecast_request.retail_charge_pct,
        model_id=forecast_request.model,
        ai_overview_enabled=forecast_request.ai_overview_enabled,
    )
    return build_success_json_response(
        message="Forecast generated.", code="FORECAST_GENERATED", other_data=result
    )
