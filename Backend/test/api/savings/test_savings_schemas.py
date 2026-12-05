from datetime import date

import pytest
from pydantic import ValidationError

from main.api.savings.savings_schemas import SavingsRequest


def test_defaults_and_date_parsing():
    request = SavingsRequest(start_date="2015-01-01")

    assert request.start_date == date(2015, 1, 1)
    assert request.gold_grams == 1.0 and request.inr_savings_amount is None
    assert request.compounding == "quarterly" and request.retail_charge_pct == 15.0


@pytest.mark.parametrize(
    "bad",
    [{"gold_grams": 0}, {"gold_grams": float("inf")}, {"inr_savings_amount": -1}, {"annual_interest_rate_pct": 999},
     {"compounding": "daily"}, {"start_date": "not-a-date"}, {"extra": 1}],
)
def test_invalid_requests_are_rejected(bad):
    with pytest.raises(ValidationError):
        SavingsRequest(**bad)


def test_the_ai_overview_switch_defaults_to_on_and_accepts_off():
    assert SavingsRequest().ai_overview_enabled is True
    assert SavingsRequest(ai_overview_enabled=False).ai_overview_enabled is False
    with pytest.raises(ValidationError):
        SavingsRequest(ai_overview_enabled="maybe")
