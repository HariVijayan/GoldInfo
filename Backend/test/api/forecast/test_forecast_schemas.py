import pytest
from pydantic import ValidationError

from main.api.forecast.forecast_schemas import ForecastRequest


def test_defaults_describe_a_standard_forecast():
    request = ForecastRequest()

    assert request.horizon_weeks == 52 and request.frequency == "weekly"
    assert request.retail_charge_pct == 15.0 and request.model is None


@pytest.mark.parametrize("bad", [{"horizon_weeks": 0}, {"horizon_weeks": 99999}, {"frequency": "hourly"}, {"unknown": 1}])
def test_invalid_requests_are_rejected(bad):
    with pytest.raises(ValidationError):
        ForecastRequest(**bad)


def test_the_ai_overview_switch_defaults_to_on_and_accepts_off():
    assert ForecastRequest().ai_overview_enabled is True
    assert ForecastRequest(ai_overview_enabled=False).ai_overview_enabled is False
    with pytest.raises(ValidationError):
        ForecastRequest(ai_overview_enabled="maybe")
