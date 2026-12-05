"""Savings (Monthly) endpoint."""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from main.api.api_routes import ROUTE_SAVINGS_MONTHLY
from main.api.savings_monthly.savings_monthly_schemas import MonthlySavingsRequest
from main.core.responses.api_response import build_success_json_response
from main.services.savings_monthly.monthly_service import (
    run_monthly_savings_comparison,
)

router = APIRouter(tags=["savings-monthly"])


@router.post(ROUTE_SAVINGS_MONTHLY)
def create_monthly_savings_comparison(
    request: MonthlySavingsRequest | None = None,
) -> JSONResponse:
    monthly_request = request or MonthlySavingsRequest()

    result = run_monthly_savings_comparison(
        start_date=monthly_request.start_date,
        monthly_investment_inr=monthly_request.monthly_investment_inr,
        annual_interest_rate_pct=monthly_request.annual_interest_rate_pct,
        compounding=monthly_request.compounding,
        buy_rule=monthly_request.buy_rule,
        retail_charge_pct=monthly_request.retail_charge_pct,
        model_id=monthly_request.model,
        ai_overview_enabled=monthly_request.ai_overview_enabled,
    )
    return build_success_json_response(
        message="Monthly savings comparison generated.",
        code="MONTHLY_SAVINGS_COMPARISON_GENERATED",
        other_data=result,
    )
