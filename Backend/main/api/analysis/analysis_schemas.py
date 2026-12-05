"""Request body of the Historical analysis endpoints."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

from main.api.shared.request_fields import (
    ai_overview_enabled_field,
    model_id_field,
    retail_charge_field,
)
from main.services.analysis.analysis_service import SUPPORTED_HISTORY_PERIODS


class AnalysisRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    period: Literal[SUPPORTED_HISTORY_PERIODS]  # type: ignore[valid-type]

    # None selects the server default (GOLDINFO_DEFAULT_MODEL).
    model: str | None = model_id_field()
    ai_overview_enabled: bool = ai_overview_enabled_field()

    retail_charge_pct: float = retail_charge_field()
