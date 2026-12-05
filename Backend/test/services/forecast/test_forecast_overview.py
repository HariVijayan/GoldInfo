from main.core.config.settings import get_settings
from main.core.llm.overview_prompts import build_combined_prompt, build_system_message, estimate_token_count
from main.services.forecast.forecast_overview import (
    TEMPLATE_PATH,
    build_forecast_overview_facts,
    build_forecast_overview_subject,
)


def _facts(result):
    return build_forecast_overview_facts(
        request_parameters=result["request"], forecast=result["forecast"],
        retail_view=result["retail"], model_details=result["model"],
    )


def test_original_facts_cover_all_three_series_with_finished_numbers(forecast_run_result):
    facts = _facts(forecast_run_result)["original"]
    gram = facts["gold_inr_per_gram"]
    end_of_horizon = forecast_run_result["forecast"]["end_of_horizon"]["gold_inr_per_gram"]

    assert {"gold_usd", "inr_per_usd", "gold_inr_per_gram"} <= set(facts)
    assert gram["forecast_at_end"] == round(end_of_horizon["forecast"], 2)
    assert gram["change_pct"] == round(end_of_horizon["change_pct"], 2)
    assert gram["range_width_pct_of_forecast"] > 0
    assert facts["horizon_weeks"] == 26 and facts["range_level_pct"] == 80


def test_the_path_extremes_are_calculated_here_not_left_to_the_model(forecast_run_result):
    facts = _facts(forecast_run_result)["original"]["gram_path"]
    values = [point["gold_inr_per_gram"] for point in forecast_run_result["forecast"]["points"]]

    assert facts["highest_forecast_value"] == round(max(values), 2)
    assert facts["lowest_forecast_value"] == round(min(values), 2)


def test_retail_facts_are_marked_up_and_keep_the_same_percentage(forecast_run_result):
    facts = _facts(forecast_run_result)
    original_gram = facts["original"]["gold_inr_per_gram"]
    retail_gram = facts["retail"]["gold_inr_per_gram"]

    assert "gold_usd" not in facts["retail"]
    assert retail_gram["forecast_at_end"] > original_gram["forecast_at_end"]
    assert retail_gram["change_pct"] == original_gram["change_pct"]


def test_backtest_results_are_summarised_per_horizon(forecast_run_result):
    backtest = _facts(forecast_run_result)["original"]["backtest"]

    assert backtest["origins_tested"] >= 3
    assert isinstance(backtest["horizons"][0]["model_beats_no_change"], bool)


def test_a_missing_backtest_is_empty(forecast_run_result):
    result = {**forecast_run_result, "model": {**forecast_run_result["model"], "backtest": None}}

    assert _facts(result)["original"]["backtest"] == {"origins_tested": None, "horizons": []}


def test_the_prompt_is_a_written_briefing_with_the_numbers_in_sentences(forecast_run_result):
    facts = _facts(forecast_run_result)
    prompt = build_forecast_overview_subject(facts, 15).statistics_prompt
    gram = facts["original"]["gold_inr_per_gram"]

    assert f"Gold in rupees per gram is {gram['latest']:,.2f} rupees today." in prompt
    assert f"a change of {gram['change_pct']:+.2f}%" in prompt
    assert "possible direction, not a promise" in prompt
    assert "flat 15% retail charge" in prompt and "HOW RELIABLE THE METHOD HAS BEEN" in prompt
    assert "None" not in prompt and "{" not in prompt and "[[" not in prompt and "{{" not in prompt


def test_without_a_backtest_that_section_is_left_out(forecast_run_result):
    result = {**forecast_run_result, "model": {**forecast_run_result["model"], "backtest": None}}

    prompt = build_forecast_overview_subject(_facts(result), 15).statistics_prompt

    assert "HOW RELIABLE" not in prompt


def test_the_template_exists():
    assert TEMPLATE_PATH.is_file()


def test_the_real_prompt_fits_the_small_model_budget(forecast_run_result):
    prompt = build_combined_prompt(build_forecast_overview_subject(_facts(forecast_run_result), 15))

    assert estimate_token_count(build_system_message()["content"] + prompt) < get_settings().prompt_token_budget
