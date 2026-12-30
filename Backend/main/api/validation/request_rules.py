"""
What every API request may contain: one table, one place.

A key that is not listed for its route is refused. A new endpoint must be added
here, or its requests are refused.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Callable, Mapping

from main.api import api_routes as routes
from main.api.validation import field_rules as rules
from main.core.config.settings import MAXIMUM_TREND_LIMIT
from main.core.llm.model_pipelines import MODEL_ID_PATTERN
from main.services.analysis.analysis_service import SUPPORTED_HISTORY_PERIODS
from main.services.forecast.forecast_service import (
    MAXIMUM_FORECAST_HORIZON_WEEKS,
    SUPPORTED_FORECAST_FREQUENCIES,
)
from main.services.savings.savings_service import (
    MAXIMUM_ANNUAL_INTEREST_RATE_PCT,
    MAXIMUM_GOLD_GRAMS,
    MAXIMUM_INR_SAVINGS_AMOUNT,
    SUPPORTED_COMPOUNDING_MODES,
)
from main.services.savings_monthly.monthly_calculations import SUPPORTED_BUY_RULES
from main.services.savings_monthly.monthly_service import MAXIMUM_MONTHLY_INVESTMENT_INR
from main.services.shared.retail_pricing import MAXIMUM_RETAIL_CHARGE_PCT, MINIMUM_RETAIL_CHARGE_PCT
from main.services.trend.trend_service import (
    MAXIMUM_THRESHOLD_PCT,
    MINIMUM_THRESHOLD_PCT,
    SUPPORTED_SELECTIONS,
)

# (field, message) for each thing wrong between several values.
Problems = list[tuple[str, str]]


@dataclass(frozen=True)
class Field:
    """One accepted body key: its check, and whether it is required or may be null."""

    check: rules.Check
    required: bool = False
    # True when an explicit null means "use the default".
    nullable: bool = False


@dataclass(frozen=True)
class RequestRules:
    """Everything one route accepts: its keys, whether the body may be empty, and checks across keys."""

    fields: Mapping[str, Field]
    # True when the request may be sent with no body at all.
    body_optional: bool = False
    # Rules involving more than one value; run once every single value is sound.
    cross_check: Callable[[Mapping[str, Any]], Problems] | None = None


def _check_trend_range(payload: Mapping[str, Any]) -> Problems:
    """Require either a period or a sensible date range for trend analysis."""
    start, end = payload.get("start_date"), payload.get("end_date")
    if (payload.get("period") is None) != (start is not None or end is not None):
        return [("period", "send either a period or a start and/or end date")]
    if start and end and date.fromisoformat(start) >= date.fromisoformat(end):
        return [("start_date", "must be before end_date")]
    return []


_COMMON_FIELDS = {
    "model": Field(rules.text_matching(MODEL_ID_PATTERN, 100), nullable=True),
    "ai_overview_enabled": Field(rules.boolean),
}
_RETAIL_FIELDS = {
    "retail_charge_pct": Field(rules.number(MINIMUM_RETAIL_CHARGE_PCT, MAXIMUM_RETAIL_CHARGE_PCT)),
}
_DEPOSIT_FIELDS = {
    "start_date": Field(rules.iso_date, nullable=True),
    "annual_interest_rate_pct": Field(rules.number(0, MAXIMUM_ANNUAL_INTEREST_RATE_PCT)),
    "compounding": Field(rules.one_of(SUPPORTED_COMPOUNDING_MODES)),
}

_ANALYZE = RequestRules(
    {"period": Field(rules.one_of(SUPPORTED_HISTORY_PERIODS), required=True), **_RETAIL_FIELDS, **_COMMON_FIELDS}
)
_TREND = RequestRules(
    {
        "period": Field(rules.one_of(SUPPORTED_HISTORY_PERIODS), nullable=True),
        "start_date": Field(rules.iso_date, nullable=True),
        "end_date": Field(rules.iso_date, nullable=True),
        "spike_threshold_pct": Field(rules.number(MINIMUM_THRESHOLD_PCT, MAXIMUM_THRESHOLD_PCT), nullable=True),
        "fall_threshold_pct": Field(rules.number(MINIMUM_THRESHOLD_PCT, MAXIMUM_THRESHOLD_PCT), nullable=True),
        "selection": Field(rules.one_of(SUPPORTED_SELECTIONS)),
        "limit": Field(rules.whole_number(1, MAXIMUM_TREND_LIMIT), nullable=True),
        **_COMMON_FIELDS,
    },
    cross_check=_check_trend_range,
)
_FORECAST = RequestRules(
    {
        "horizon_weeks": Field(rules.whole_number(1, MAXIMUM_FORECAST_HORIZON_WEEKS)),
        "frequency": Field(rules.one_of(SUPPORTED_FORECAST_FREQUENCIES)),
        **_RETAIL_FIELDS,
        **_COMMON_FIELDS,
    },
    body_optional=True,
)
_SAVINGS = RequestRules(
    {
        "gold_grams": Field(rules.number(0, MAXIMUM_GOLD_GRAMS, above_minimum=True)),
        "inr_savings_amount": Field(
            rules.number(0, MAXIMUM_INR_SAVINGS_AMOUNT, above_minimum=True), nullable=True
        ),
        **_DEPOSIT_FIELDS,
        **_RETAIL_FIELDS,
        **_COMMON_FIELDS,
    },
    body_optional=True,
)
_SAVINGS_MONTHLY = RequestRules(
    {
        "monthly_investment_inr": Field(
            rules.number(0, MAXIMUM_MONTHLY_INVESTMENT_INR, above_minimum=True)
        ),
        "buy_rule": Field(rules.one_of(SUPPORTED_BUY_RULES)),
        **_DEPOSIT_FIELDS,
        **_RETAIL_FIELDS,
        **_COMMON_FIELDS,
    },
    body_optional=True,
)
# Requests that take neither a body nor query parameters.
_NOTHING = RequestRules({}, body_optional=True)

REQUEST_RULES: Mapping[tuple[str, str], RequestRules] = {
    ("POST", routes.ROUTE_ANALYZE): _ANALYZE,
    ("POST", routes.ROUTE_ANALYZE_STREAM): _ANALYZE,
    ("POST", routes.ROUTE_TREND): _TREND,
    ("POST", routes.ROUTE_TREND_STREAM): _TREND,
    ("POST", routes.ROUTE_FORECAST): _FORECAST,
    ("POST", routes.ROUTE_FORECAST_STREAM): _FORECAST,
    ("POST", routes.ROUTE_SAVINGS): _SAVINGS,
    ("POST", routes.ROUTE_SAVINGS_STREAM): _SAVINGS,
    ("POST", routes.ROUTE_SAVINGS_MONTHLY): _SAVINGS_MONTHLY,
    ("POST", routes.ROUTE_SAVINGS_MONTHLY_STREAM): _SAVINGS_MONTHLY,
    ("GET", routes.ROUTE_HEALTH): _NOTHING,
    ("GET", routes.ROUTE_MODELS): _NOTHING,
    ("GET", routes.ROUTE_SAVINGS_DATA_RANGE): _NOTHING,
}
