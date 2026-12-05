"""Savings (Lumpsum) endpoints: the available date range and the comparison."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from main.api.api_routes import ROUTE_SAVINGS, ROUTE_SAVINGS_DATA_RANGE
from main.api.savings.savings_schemas import SavingsRequest
from main.core.responses.api_response import build_success_json_response
from main.services.savings.savings_service import (
    get_savings_data_range,
    run_savings_comparison,
)

router = APIRouter(tags=["savings"])


@router.get(ROUTE_SAVINGS_DATA_RANGE)
def read_savings_data_range() -> JSONResponse:
    return build_success_json_response(
        message="Available date range read.",
        code="DATA_RANGE_READ",
        other_data=get_savings_data_range(),
    )


@router.post(ROUTE_SAVINGS)
def create_savings_comparison(request: SavingsRequest | None = None) -> JSONResponse:
    savings_request = request or SavingsRequest()

    result = run_savings_comparison(
        start_date=savings_request.start_date,
        gold_grams=savings_request.gold_grams,
        inr_savings_amount=savings_request.inr_savings_amount,
        annual_interest_rate_pct=savings_request.annual_interest_rate_pct,
        compounding=savings_request.compounding,
        retail_charge_pct=savings_request.retail_charge_pct,
        model_id=savings_request.model,
        ai_overview_enabled=savings_request.ai_overview_enabled,
    )
    return build_success_json_response(
        message="Savings comparison generated.",
        code="SAVINGS_COMPARISON_GENERATED",
        other_data=result,
    )
