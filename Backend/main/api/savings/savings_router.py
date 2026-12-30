"""Savings (Lumpsum) endpoints: the request body, the available date range, the comparison, and its live stream.
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from main.api.api_routes import ROUTE_SAVINGS, ROUTE_SAVINGS_DATA_RANGE, ROUTE_SAVINGS_STREAM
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
    DEFAULT_GOLD_GRAMS,
    MAXIMUM_ANNUAL_INTEREST_RATE_PCT,
    MAXIMUM_GOLD_GRAMS,
    MAXIMUM_INR_SAVINGS_AMOUNT,
    get_savings_data_range,
    run_savings_comparison,
)
from main.services.shared.run_progress import ProgressHandler


class SavingsRequest(BaseModel):
    """The accepted body of a lump-sum savings comparison request; unknown keys are refused."""

    model_config = ConfigDict(extra="forbid")

    # None means the oldest date with data.
    start_date: date | None = None

    gold_grams: float = Field(
        default=DEFAULT_GOLD_GRAMS,
        gt=0,
        le=MAXIMUM_GOLD_GRAMS,
        allow_inf_nan=False,
    )

    # None means "the same money the gold cost on the start date".
    inr_savings_amount: float | None = Field(
        default=None,
        gt=0,
        le=MAXIMUM_INR_SAVINGS_AMOUNT,
        allow_inf_nan=False,
    )

    annual_interest_rate_pct: float = Field(
        default=DEFAULT_ANNUAL_INTEREST_RATE_PCT,
        ge=0,
        le=MAXIMUM_ANNUAL_INTEREST_RATE_PCT,
        allow_inf_nan=False,
    )

    compounding: Literal[SUPPORTED_COMPOUNDING_MODES] = DEFAULT_COMPOUNDING  # type: ignore[valid-type]
    retail_charge_pct: float = retail_charge_field()
    model: str | None = model_id_field()
    ai_overview_enabled: bool = ai_overview_enabled_field()


router = APIRouter(tags=["savings"])


SAVINGS_MESSAGE = "Savings comparison generated."


SAVINGS_CODE = "SAVINGS_COMPARISON_GENERATED"


def _run_in_slot(*arguments) -> dict:
    """Run the lump-sum savings comparison while holding one of the server's run slots."""
    release_slot = acquire_run_slot()
    try:
        return _run(*arguments)
    finally:
        release_slot()


def _run(request: SavingsRequest, progress_handler: ProgressHandler | None = None) -> dict:
    """Hand the request's values to the lump-sum savings comparison service."""
    return run_savings_comparison(
        start_date=request.start_date,
        gold_grams=request.gold_grams,
        inr_savings_amount=request.inr_savings_amount,
        annual_interest_rate_pct=request.annual_interest_rate_pct,
        compounding=request.compounding,
        retail_charge_pct=request.retail_charge_pct,
        model_id=request.model,
        ai_overview_enabled=request.ai_overview_enabled,
        progress_handler=progress_handler,
    )


@router.get(ROUTE_SAVINGS_DATA_RANGE)
def read_savings_data_range() -> JSONResponse:
    """Return the first and last date a comparison can use."""
    return build_success_json_response(
        message="Available date range read.",
        code="DATA_RANGE_READ",
        other_data=get_savings_data_range(),
    )


@router.post(ROUTE_SAVINGS)
def create_savings_comparison(request: SavingsRequest | None = None) -> JSONResponse:
    """Answer one lump-sum savings comparison request with the finished result."""
    return build_success_json_response(
        message=SAVINGS_MESSAGE, code=SAVINGS_CODE, other_data=_run_in_slot(request or SavingsRequest())
    )


@router.post(ROUTE_SAVINGS_STREAM)
async def create_savings_comparison_stream(request: SavingsRequest | None = None) -> StreamingResponse:
    """Stream the lump-sum savings comparison as server-sent events while it runs."""
    savings_request = request or SavingsRequest()
    return build_event_stream_response(
        lambda progress_handler: _run(savings_request, progress_handler), SAVINGS_MESSAGE, SAVINGS_CODE
    )
