"""Request fields every feature shares, defined once."""

from __future__ import annotations

from pydantic import Field

from main.core.llm.pipelines.registry import MODEL_ID_PATTERN
from main.services.shared.retail_pricing import (
    DEFAULT_RETAIL_CHARGE_PCT,
    MAXIMUM_RETAIL_CHARGE_PCT,
    MINIMUM_RETAIL_CHARGE_PCT,
)


def retail_charge_field():
    """Flat percentage added to INR prices for the retail view."""

    return Field(
        default=DEFAULT_RETAIL_CHARGE_PCT,
        ge=MINIMUM_RETAIL_CHARGE_PCT,
        le=MAXIMUM_RETAIL_CHARGE_PCT,
        allow_inf_nan=False,
    )


def ai_overview_enabled_field():
    """False turns the AI Overview off: no model is checked or called."""

    return Field(default=True)


def model_id_field():
    """The AI model for the overview. None selects the server default."""

    return Field(
        default=None,
        min_length=1,
        max_length=100,
        pattern=MODEL_ID_PATTERN.pattern,
    )
