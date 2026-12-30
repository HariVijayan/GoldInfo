"""Savings (Monthly) endpoints: the request body, one plain request and one live stream.
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from main.api.api_routes import ROUTE_SAVINGS_MONTHLY, ROUTE_SAVINGS_MONTHLY_STREAM
from main.api.shared.request_fields import (
    ai_overview_enabled_field,
    model_id_field,
    retail_charge_field,
)
from main.api.shared.run_event_stream import build_event_stream_response
from main.core.responses.api_response import build_success_json_response
from main.core.security.run_slots import acquire_run_slot
from main.services.savings.savings_calculations import SUPPORTED_COMPOUNDING_MODES
from main.services.savings.savings_service import (
    DEFAULT_ANNUAL_INTEREST_RATE_PCT,
    DEFAULT_COMPOUNDING,
    MAXIMUM_ANNUAL_INTEREST_RATE_PCT,
)
from main.services.savings_monthly.monthly_calculations import SUPPORTED_BUY_RULES
from main.services.savings_monthly.monthly_service import (
    DEFAULT_BUY_RULE,
    DEFAULT_MONTHLY_INVESTMENT_INR,
    MAXIMUM_MONTHLY_INVESTMENT_INR,
    run_monthly_savings_comparison,
)
from main.services.shared.run_progress import ProgressHandler


class MonthlySavingsRequest(BaseModel):
    """The accepted body of a monthly savings comparison request; unknown keys are refused."""

    model_config = ConfigDict(extra="forbid")

    # None means the oldest date with data.
    start_date: date | None = None

    monthly_investment_inr: float = Field(
        default=DEFAULT_MONTHLY_INVESTMENT_INR,
        gt=0,
        le=MAXIMUM_MONTHLY_INVESTMENT_INR,
        allow_inf_nan=False,
    )

    annual_interest_rate_pct: float = Field(
        default=DEFAULT_ANNUAL_INTEREST_RATE_PCT,
        ge=0,
        le=MAXIMUM_ANNUAL_INTEREST_RATE_PCT,
        allow_inf_nan=False,
    )

    compounding: Literal[SUPPORTED_COMPOUNDING_MODES] = DEFAULT_COMPOUNDING  # type: ignore[valid-type]
    buy_rule: Literal[SUPPORTED_BUY_RULES] = DEFAULT_BUY_RULE  # type: ignore[valid-type]
    retail_charge_pct: float = retail_charge_field()
    model: str | None = model_id_field()
    ai_overview_enabled: bool = ai_overview_enabled_field()


router = APIRouter(tags=["savings-monthly"])


MONTHLY_MESSAGE = "Monthly savings comparison generated."


MONTHLY_CODE = "MONTHLY_SAVINGS_COMPARISON_GENERATED"


def _run_in_slot(*arguments) -> dict:
    """Run the monthly savings comparison while holding one of the server's run slots."""
    release_slot = acquire_run_slot()
    try:
        return _run(*arguments)
    finally:
        release_slot()


def _run(request: MonthlySavingsRequest, progress_handler: ProgressHandler | None = None) -> dict:
    """Hand the request's values to the monthly savings comparison service."""
    return run_monthly_savings_comparison(
        start_date=request.start_date,
        monthly_investment_inr=request.monthly_investment_inr,
        annual_interest_rate_pct=request.annual_interest_rate_pct,
        compounding=request.compounding,
        buy_rule=request.buy_rule,
        retail_charge_pct=request.retail_charge_pct,
        model_id=request.model,
        ai_overview_enabled=request.ai_overview_enabled,
        progress_handler=progress_handler,
    )


@router.post(ROUTE_SAVINGS_MONTHLY)
def create_monthly_savings_comparison(request: MonthlySavingsRequest | None = None) -> JSONResponse:
    """Answer one monthly savings comparison request with the finished result."""
    return build_success_json_response(
        message=MONTHLY_MESSAGE, code=MONTHLY_CODE, other_data=_run_in_slot(request or MonthlySavingsRequest())
    )


@router.post(ROUTE_SAVINGS_MONTHLY_STREAM)
async def create_monthly_savings_comparison_stream(
    request: MonthlySavingsRequest | None = None,
) -> StreamingResponse:
    """Stream the monthly savings comparison as server-sent events while it runs."""
    monthly_request = request or MonthlySavingsRequest()
    return build_event_stream_response(
        lambda progress_handler: _run(monthly_request, progress_handler), MONTHLY_MESSAGE, MONTHLY_CODE
    )
