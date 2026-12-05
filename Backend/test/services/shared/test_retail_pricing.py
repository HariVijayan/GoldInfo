import pytest

from main.services.shared.retail_pricing import (
    DEFAULT_RETAIL_CHARGE_PCT,
    build_retail_forecast_view,
    build_retail_gold_datasets,
    format_charge_label,
    retail_multiplier,
    validate_retail_charge_pct,
)


@pytest.mark.parametrize("valid_value", [0, 15, 12.5, 100])
def test_valid_charges_are_returned_as_floats(valid_value):
    assert validate_retail_charge_pct(valid_value) == float(valid_value)


@pytest.mark.parametrize("invalid_value", [-1, 100.1, float("nan"), float("inf"), True, "15", None])
def test_invalid_charges_are_rejected(invalid_value):
    with pytest.raises(ValueError):
        validate_retail_charge_pct(invalid_value)


def test_multiplier_and_label():
    assert DEFAULT_RETAIL_CHARGE_PCT == 15.0
    assert retail_multiplier(15) == pytest.approx(1.15)
    assert format_charge_label(15.0) == "15" and format_charge_label(12.5) == "12.5"


def test_retail_datasets_scale_rupee_prices_only():
    converted = {
        "gold_inr_per_ounce": [
            {"date": "2026-01-02", "gold_usd_per_ounce": 2000.0, "inr_per_usd": 80.0, "gold_inr_per_ounce": 160000.0}
        ],
        "gold_inr_per_gram": [
            {"date": "2026-01-02", "gold_inr_per_ounce": 160000.0, "gold_inr_per_gram": 5144.0}
        ],
        "metadata": {
            "gold_inr_per_ounce": {"name": "o", "unit": "INR/oz"},
            "gold_inr_per_gram": {"name": "g", "unit": "INR/g"},
        },
    }

    retail = build_retail_gold_datasets(converted, 10)

    assert retail["gold_inr_per_ounce"][0]["gold_inr_per_ounce"] == pytest.approx(176000.0)
    assert retail["gold_inr_per_ounce"][0]["gold_usd_per_ounce"] == 2000.0
    assert retail["gold_inr_per_gram"][0]["gold_inr_per_gram"] == pytest.approx(5658.4)
    assert "retail, +10%" in retail["metadata"]["gold_inr_per_gram"]["unit"]
    assert converted["gold_inr_per_gram"][0]["gold_inr_per_gram"] == 5144.0  # input untouched


def test_retail_forecast_view_scales_the_path_and_keeps_percentages():
    forecast_points = [
        {"step": 1, "date": "2026-02-01", "gold_inr_per_gram": 100.0,
         "bounds": {"gold_inr_per_gram": {"lower": 90.0, "upper": 110.0}}}
    ]
    end_of_horizon = {"latest": 90.0, "forecast": 100.0, "lower": 90.0, "upper": 110.0, "change_pct": 11.11}
    history_points = [{"date": "2026-01-01", "gold_inr_per_gram": 90.0}]

    view = build_retail_forecast_view(20, forecast_points, end_of_horizon, history_points, "gold_inr_per_gram")

    assert view["forecast_points"][0]["gold_inr_per_gram"] == pytest.approx(120.0)
    assert view["forecast_points"][0]["upper"] == pytest.approx(132.0)
    assert view["end_of_horizon"]["forecast"] == pytest.approx(120.0)
    assert view["end_of_horizon"]["change_pct"] == pytest.approx(11.11)
