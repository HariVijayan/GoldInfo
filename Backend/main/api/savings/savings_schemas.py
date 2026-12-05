"""Request body of the Savings (Lumpsum) endpoint."""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from main.api.shared.request_fields import (
    ai_overview_enabled_field,
    model_id_field,
    retail_charge_field,
)
from main.services.savings.savings_calculations import SUPPORTED_COMPOUNDING_MODES
from main.services.savings.savings_service import (
    DEFAULT_ANNUAL_INTEREST_RATE_PCT,
    DEFAULT_COMPOUNDING,
    DEFAULT_GOLD_GRAMS,
    MAXIMUM_ANNUAL_INTEREST_RATE_PCT,
    MAXIMUM_GOLD_GRAMS,
    MAXIMUM_INR_SAVINGS_AMOUNT,
)


class SavingsRequest(BaseModel):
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
