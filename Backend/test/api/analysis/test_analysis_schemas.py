import pytest
from pydantic import ValidationError

from main.api.analysis.analysis_schemas import AnalysisRequest


def test_a_period_is_required_and_other_fields_default():
    request = AnalysisRequest(period="1y")

    assert request.retail_charge_pct == 15.0 and request.model is None
    with pytest.raises(ValidationError):
        AnalysisRequest()


@pytest.mark.parametrize("bad", [{"period": "forever"}, {"period": "1y", "goal": "anything"}, {"period": "1y", "model": "bad name"}])
def test_invalid_requests_are_rejected(bad):
    with pytest.raises(ValidationError):
        AnalysisRequest(**bad)


def test_the_ai_overview_switch_defaults_to_on_and_accepts_off():
    assert AnalysisRequest(period="1y").ai_overview_enabled is True
    assert AnalysisRequest(period="1y", ai_overview_enabled=False).ai_overview_enabled is False
    with pytest.raises(ValidationError):
        AnalysisRequest(period="1y", ai_overview_enabled="maybe")
