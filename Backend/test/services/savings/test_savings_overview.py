import json

from main.core.config.settings import get_settings
from main.core.llm.overview_prompts import build_combined_prompt, build_system_message, estimate_token_count
from main.services.savings.savings_overview import (
    TEMPLATE_PATH,
    build_savings_overview_facts,
    build_savings_overview_subject,
)


def _facts(result):
    return build_savings_overview_facts(result["views"], result["request"])


def test_facts_hold_the_final_comparison_numbers(savings_run_result):
    facts = _facts(savings_run_result)["original"]
    summary = savings_run_result["views"]["original"]["summary"]

    assert facts["gold"]["current_value_inr"] == round(summary["gold"]["current_value_inr"], 2)
    assert facts["inr_savings"]["final_value_inr"] == round(summary["inr_savings"]["final_value_inr"], 2)
    assert facts["comparison"]["leader"] in {
        "gold finished ahead", "the interest-bearing savings finished ahead", "gold and savings finished level",
    }
    assert facts["start_date"] == savings_run_result["request"]["effective_start_date"]


def test_calendar_year_counts_are_calculated_here(savings_run_result):
    facts = _facts(savings_run_result)["original"]["calendar_years"]
    rows = savings_run_result["views"]["original"]["calendar_years"]

    assert facts["years_counted"] == len(rows)
    assert facts["years_gold_beat_savings"] == sum(1 for row in rows if row["gold_beat_savings"])
    assert facts["best_year_for_gold"]["gold_change_pct"] >= facts["worst_year_for_gold"]["gold_change_pct"]


def test_no_timeline_rows_are_sent_to_the_model(savings_run_result):
    serialized = json.dumps(_facts(savings_run_result))

    assert "timeline" not in serialized and len(serialized) < 6000


def test_retail_facts_show_the_purchase_charge(savings_run_result):
    facts = _facts(savings_run_result)

    assert facts["retail"]["gold"]["purchase_charge_pct"] == 15.0
    assert facts["original"]["gold"]["purchase_charge_pct"] == 0.0
    assert facts["retail"]["gold"]["invested_inr"] > facts["original"]["gold"]["invested_inr"]


def test_a_request_without_calendar_years_is_handled(savings_run_result):
    result = {**savings_run_result, "views": {name: {**view, "calendar_years": []} for name, view in savings_run_result["views"].items()}}

    assert _facts(result)["original"]["calendar_years"]["years_counted"] is None


def test_the_prompt_is_a_written_briefing_with_the_numbers_in_sentences(savings_run_result):
    facts = _facts(savings_run_result)
    prompt = build_savings_overview_subject(facts, 15).statistics_prompt
    gold = facts["original"]["gold"]

    assert f"is worth {gold['current_value_inr']:,.2f} rupees" in prompt
    assert f"{gold['cagr_pct']:+.2f}% a year" in prompt
    assert "This describes the past only." in prompt and "flat 15% retail charge" in prompt
    assert "Result: " in prompt and "DOES THE START DATE MATTER?" in prompt
    assert "None" not in prompt and "{" not in prompt and "[[" not in prompt


def test_the_rolling_holding_periods_become_one_sentence_each(savings_run_result):
    prompt = build_savings_overview_subject(_facts(savings_run_result), 15).statistics_prompt

    assert prompt.count("- Held for ") == len(savings_run_result["views"]["original"]["holding_period_outcomes"])


def test_without_calendar_years_that_sentence_is_dropped(savings_run_result):
    result = {**savings_run_result, "views": {name: {**view, "calendar_years": []} for name, view in savings_run_result["views"].items()}}

    prompt = build_savings_overview_subject(_facts(result), 15).statistics_prompt

    assert "calendar years in the data" not in prompt


def test_the_template_exists_and_the_real_prompt_fits_the_small_model_budget(savings_run_result):
    prompt = build_combined_prompt(build_savings_overview_subject(_facts(savings_run_result), 15))

    assert TEMPLATE_PATH.is_file()
    assert estimate_token_count(build_system_message()["content"] + prompt) < get_settings().prompt_token_budget
