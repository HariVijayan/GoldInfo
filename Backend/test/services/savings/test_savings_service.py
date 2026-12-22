from datetime import date

import pandas as pd
import pytest

from main.core.errors.application_errors import (
    InputValidationError,
    MarketDataUnavailableError,
    ModelProviderUnavailableError,
)
from main.services.savings.savings_service import (
    build_static_caveats,
    find_start_position,
    get_savings_data_range,
    run_savings_comparison,
)


def test_result_has_both_views_and_the_overview(savings_run_result):
    result = savings_run_result

    assert set(result["views"]) == {"original", "retail"}
    assert result["ai_overview"]["status"] == "generated"
    assert result["data_range"]["latest_date"] > result["data_range"]["earliest_date"]
    assert "status" not in result


def test_gold_and_savings_values_follow_from_the_inputs(savings_run_result):
    summary = savings_run_result["views"]["original"]["summary"]

    gold, savings = summary["gold"], summary["inr_savings"]
    assert gold["current_value_inr"] == pytest.approx(gold["grams"] * gold["end_price_per_gram"])
    assert savings["principal_inr"] == pytest.approx(gold["invested_inr"])
    assert savings["final_value_inr"] > savings["principal_inr"]


def test_the_retail_view_pays_more_for_the_same_gold(savings_run_result):
    original = savings_run_result["views"]["original"]["summary"]["gold"]
    retail = savings_run_result["views"]["retail"]["summary"]["gold"]

    assert retail["invested_inr"] == pytest.approx(original["invested_inr"] * 1.15)
    assert retail["current_value_inr"] == pytest.approx(original["current_value_inr"])


def test_data_range_reports_the_market_window(synthetic_market):
    data_range = get_savings_data_range()

    assert data_range["earliest_date"] == "2004-01-01" or data_range["earliest_date"] > "2003"
    assert data_range["aligned_observations"] > 1000 and data_range["is_stale"] is False


def test_savings_are_returned_when_the_model_is_unavailable(synthetic_market, install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))

    result = run_savings_comparison(start_date=date(2018, 1, 1))

    assert result["views"]["original"]["summary"]["gold"]["grams"] == 1.0
    assert result["ai_overview"]["status"] == "unavailable"
    report = result["metadata"]["files"][-1]["content"]
    assert "Not generated: Ollama is stopped." in report


def test_start_position_moves_to_the_next_trading_day_with_a_warning():
    frame = pd.DataFrame({"x": [1, 2, 3]}, index=pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06"]))
    warnings: list[str] = []

    position = find_start_position(frame, date(2026, 1, 3), warnings)

    assert position == 1 and "weekend or holiday" in warnings[0]


def test_start_before_the_data_uses_the_first_date():
    frame = pd.DataFrame({"x": [1, 2]}, index=pd.to_datetime(["2026-01-02", "2026-01-05"]))
    warnings: list[str] = []

    assert find_start_position(frame, date(2000, 1, 1), warnings) == 0
    assert "Data starts on 2026-01-02" in warnings[0]
    assert find_start_position(frame, None, []) == 0


def test_start_after_the_data_is_rejected():
    frame = pd.DataFrame({"x": [1]}, index=pd.to_datetime(["2026-01-02"]))

    with pytest.raises(InputValidationError) as caught:
        find_start_position(frame, date(2030, 1, 1), [])

    assert caught.value.field == "start_date"


@pytest.mark.parametrize(
    ("arguments", "field"),
    [({"gold_grams": 0}, "gold_grams"), ({"gold_grams": 1e9}, "gold_grams"),
     ({"inr_savings_amount": -5}, "inr_savings_amount"), ({"annual_interest_rate_pct": 500}, "annual_interest_rate_pct"),
     ({"compounding": "daily"}, "compounding"), ({"retail_charge_pct": -1}, "retail_charge_pct")],
)
def test_invalid_inputs_are_rejected(synthetic_market, arguments, field):
    with pytest.raises(InputValidationError) as caught:
        run_savings_comparison(**arguments)

    assert caught.value.field == field


def test_a_start_date_with_no_trading_day_left_is_rejected(synthetic_market):
    with pytest.raises(InputValidationError):
        run_savings_comparison(start_date=date(2026, 11, 20))


def test_market_data_failure_is_a_502(monkeypatch, install_pipeline):
    install_pipeline()
    monkeypatch.setattr("main.services.shared.market_data.yf.download", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline")))

    with pytest.raises(MarketDataUnavailableError):
        run_savings_comparison()


def test_caveats_state_the_retail_charge_and_that_this_is_not_advice():
    caveats = build_static_caveats(15)

    assert any("15%" in caveat for caveat in caveats)
    assert any("not financial advice" in caveat for caveat in caveats)


def test_turned_off_returns_the_comparison_without_checking_the_model(synthetic_market, monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)

    result = run_savings_comparison(start_date=date(2018, 1, 1), ai_overview_enabled=False)

    assert result["views"]["original"]["summary"]["gold"]["grams"] == 1.0
    assert result["ai_overview"]["status"] == "skipped"


def test_the_comparison_reports_live_progress(synthetic_market, install_pipeline):
    install_pipeline()
    events = []

    run_savings_comparison(start_date=date(2018, 1, 1), progress_handler=events.append)

    kinds = [event.type for event in events]
    messages = " | ".join(event.message for event in events)
    assert kinds[0] == "START" and kinds[-1] == "INFO"
    assert "Loading the maximum gold and USD/INR price history" in messages
    assert "Valuing the gold and the savings account day by day" in messages
    assert kinds.count("ARTIFACT") == 3
    assert max(i for i, kind in enumerate(kinds) if kind == "STEP") < kinds.index("MODEL")


def test_a_failed_comparison_still_carries_the_files_reported_so_far(synthetic_market):
    events = []

    try:
        run_savings_comparison(start_date=date(2026, 11, 20), progress_handler=events.append)
    except InputValidationError as error:
        assert error.run_metadata["file_count"] == 0
    else:
        raise AssertionError("expected a validation error")
    assert events[0].type == "START"
