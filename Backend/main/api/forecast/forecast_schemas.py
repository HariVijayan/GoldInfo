"""Request body of the Forecast endpoint."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from main.api.shared.request_fields import (
    ai_overview_enabled_field,
    model_id_field,
    retail_charge_field,
)
from main.services.forecast.forecast_service import (
    DEFAULT_FORECAST_FREQUENCY,
    DEFAULT_FORECAST_HORIZON_WEEKS,
    MAXIMUM_FORECAST_HORIZON_WEEKS,
)


class ForecastRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    horizon_weeks: int = Field(
        default=DEFAULT_FORECAST_HORIZON_WEEKS,
        ge=1,
        le=MAXIMUM_FORECAST_HORIZON_WEEKS,
    )
    frequency: Literal["daily", "weekly"] = DEFAULT_FORECAST_FREQUENCY
    retail_charge_pct: float = retail_charge_field()
    model: str | None = model_id_field()
    ai_overview_enabled: bool = ai_overview_enabled_field()
