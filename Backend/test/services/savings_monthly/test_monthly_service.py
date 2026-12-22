from datetime import date

import pytest

from main.core.errors.application_errors import (
    InputValidationError,
    ModelProviderUnavailableError,
)
from main.services.savings_monthly.monthly_service import (
    build_monthly_caveats,
    run_monthly_savings_comparison,
)


def test_result_has_both_views_skipped_months_and_the_overview(monthly_run_result):
    result = monthly_run_result

    assert set(result["views"]) == {"original", "retail"}
    assert isinstance(result["skipped_months"], list)
    assert result["ai_overview"]["status"] == "generated"
    assert "status" not in result


def test_totals_follow_from_the_installments(monthly_run_result):
    summary = monthly_run_result["views"]["original"]["summary"]

    assert summary["total_invested_inr"] == pytest.approx(
        summary["installment_count"] * monthly_run_result["request"]["monthly_investment_inr"]
    )
    assert summary["inr_rd"]["maturity_value_inr"] > summary["total_invested_inr"]


def test_the_retail_view_buys_fewer_grams_for_the_same_money(monthly_run_result):
    original = monthly_run_result["views"]["original"]["summary"]["gold"]["total_grams"]
    retail = monthly_run_result["views"]["retail"]["summary"]["gold"]["total_grams"]

    assert retail == pytest.approx(original / 1.15)


def test_results_are_returned_when_the_model_is_unavailable(synthetic_market, install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))

    result = run_monthly_savings_comparison(start_date=date(2022, 1, 1), buy_rule="first_trading_day")

    assert result["views"]["original"]["summary"]["installment_count"] > 10
    assert result["ai_overview"]["status"] == "unavailable"
    assert "Not generated: Ollama is stopped." in result["metadata"]["files"][-1]["content"]


@pytest.mark.parametrize(
    ("arguments", "field"),
    [({"monthly_investment_inr": 0}, "monthly_investment_inr"), ({"annual_interest_rate_pct": 999}, "annual_interest_rate_pct"),
     ({"compounding": "daily"}, "compounding"), ({"buy_rule": "random"}, "buy_rule"),
     ({"retail_charge_pct": 101}, "retail_charge_pct")],
)
def test_invalid_inputs_are_rejected(synthetic_market, arguments, field):
    with pytest.raises(InputValidationError) as caught:
        run_monthly_savings_comparison(**arguments)

    assert caught.value.field == field


def test_a_range_without_a_finished_buying_window_is_rejected(synthetic_market):
    with pytest.raises(InputValidationError) as caught:
        run_monthly_savings_comparison(start_date=date(2026, 11, 15))

    assert caught.value.field == "start_date"


def test_caveats_warn_about_hindsight_only_for_the_cheapest_day_rule():
    cheapest = " ".join(build_monthly_caveats(15, "lowest_in_window"))
    first_day = " ".join(build_monthly_caveats(15, "first_trading_day"))

    assert "hindsight" in cheapest.lower() and "no hindsight" not in cheapest.lower()
    assert "no hindsight" in first_day.lower()


def test_turned_off_returns_the_comparison_without_checking_the_model(synthetic_market, monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)

    result = run_monthly_savings_comparison(start_date=date(2022, 1, 1), ai_overview_enabled=False)

    assert result["views"]["original"]["summary"]["installment_count"] > 10
    assert result["ai_overview"]["status"] == "skipped"


def test_the_monthly_comparison_reports_live_progress(synthetic_market, install_pipeline):
    install_pipeline()
    events = []

    run_monthly_savings_comparison(start_date=date(2022, 1, 1), progress_handler=events.append)

    kinds = [event.type for event in events]
    messages = " | ".join(event.message for event in events)
    assert kinds[0] == "START" and kinds[-1] == "INFO"
    assert "monthly installments scheduled" in messages
    assert "Valuing the gold and the recurring deposit" in messages
    assert kinds.count("ARTIFACT") == 5
    assert max(i for i, kind in enumerate(kinds) if kind == "STEP") < kinds.index("MODEL")
