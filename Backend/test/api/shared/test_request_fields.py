import pytest
from pydantic import BaseModel, ValidationError

from main.api.shared.request_fields import model_id_field, retail_charge_field


class Sample(BaseModel):
    retail_charge_pct: float = retail_charge_field()
    model: str | None = model_id_field()


def test_defaults_are_the_standard_charge_and_no_model():
    sample = Sample()

    assert sample.retail_charge_pct == 15.0 and sample.model is None


@pytest.mark.parametrize("bad_charge", [-1, 100.5, "abc"])
def test_out_of_range_charges_are_rejected(bad_charge):
    with pytest.raises(ValidationError):
        Sample(retail_charge_pct=bad_charge)


@pytest.mark.parametrize("bad_model", ["", "has space", "a;b", "x" * 101])
def test_malformed_model_names_are_rejected(bad_model):
    with pytest.raises(ValidationError):
        Sample(model=bad_model)


def test_ollama_style_model_names_are_accepted():
    assert Sample(model="qwen2.5:1.5b").model == "qwen2.5:1.5b"


def test_the_ai_overview_is_on_by_default_and_can_be_turned_off():
    from main.api.shared.request_fields import ai_overview_enabled_field

    class Flag(BaseModel):
        ai_overview_enabled: bool = ai_overview_enabled_field()

    assert Flag().ai_overview_enabled is True
    assert Flag(ai_overview_enabled=False).ai_overview_enabled is False
    with pytest.raises(ValidationError):
        Flag(ai_overview_enabled="maybe")
