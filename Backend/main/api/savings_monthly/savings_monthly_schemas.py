"""Request body of the Savings (Monthly) endpoint."""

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
    MAXIMUM_ANNUAL_INTEREST_RATE_PCT,
)
from main.services.savings_monthly.monthly_calculations import SUPPORTED_BUY_RULES
from main.services.savings_monthly.monthly_service import (
    DEFAULT_BUY_RULE,
    DEFAULT_MONTHLY_INVESTMENT_INR,
    MAXIMUM_MONTHLY_INVESTMENT_INR,
)


class MonthlySavingsRequest(BaseModel):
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
