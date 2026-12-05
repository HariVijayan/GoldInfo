import pytest
from pydantic import ValidationError

from main.api.savings_monthly.savings_monthly_schemas import MonthlySavingsRequest


def test_defaults():
    request = MonthlySavingsRequest()

    assert request.buy_rule == "lowest_in_window" and request.compounding == "quarterly"
    assert request.monthly_investment_inr > 0 and request.model is None


@pytest.mark.parametrize("bad", [{"monthly_investment_inr": 0}, {"buy_rule": "random"}, {"compounding": "daily"}, {"extra": 1}])
def test_invalid_requests_are_rejected(bad):
    with pytest.raises(ValidationError):
        MonthlySavingsRequest(**bad)


def test_the_ai_overview_switch_defaults_to_on_and_accepts_off():
    assert MonthlySavingsRequest().ai_overview_enabled is True
    assert MonthlySavingsRequest(ai_overview_enabled=False).ai_overview_enabled is False
    with pytest.raises(ValidationError):
        MonthlySavingsRequest(ai_overview_enabled="maybe")
