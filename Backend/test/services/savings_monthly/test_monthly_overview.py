import json

from main.core.config.settings import get_settings
from main.core.llm.overview_prompts import build_combined_prompt, build_system_message, estimate_token_count
from main.services.savings_monthly.monthly_overview import (
    TEMPLATE_PATH,
    build_monthly_overview_facts,
    build_monthly_overview_subject,
)


def _facts(result):
    return build_monthly_overview_facts(result["views"], result["request"], result["skipped_months"])


def test_facts_hold_the_final_comparison_numbers(monthly_run_result):
    facts = _facts(monthly_run_result)["original"]
    summary = monthly_run_result["views"]["original"]["summary"]

    assert facts["total_invested_inr"] == round(summary["total_invested_inr"], 2)
    assert facts["gold"]["current_value_inr"] == round(summary["gold"]["current_value_inr"], 2)
    assert facts["installment_count"] == summary["installment_count"]
    assert facts["months_left_out"] == len(monthly_run_result["skipped_months"])
    assert facts["comparison"]["leader"] in {
        "gold finished ahead", "the recurring deposit finished ahead", "gold and the recurring deposit finished level",
    }


def test_the_buying_rule_is_described_in_words(monthly_run_result):
    rule = _facts(monthly_run_result)["original"]["gold_buying_rule"]

    assert rule.startswith("each month's gold bought on")


def test_year_end_counts_are_calculated_here(monthly_run_result):
    facts = _facts(monthly_run_result)["original"]["year_ends"]
    rows = monthly_run_result["views"]["original"]["year_end_rows"]

    assert facts["year_ends_counted"] == len(rows)
    assert facts["year_ends_gold_ahead"] == sum(1 for row in rows if row["gold_ahead"])
    assert facts["latest_snapshot"]["year"] == rows[-1]["year"]


def test_no_installment_or_timeline_rows_are_sent(monthly_run_result):
    serialized = json.dumps(_facts(monthly_run_result))

    assert "installments\"" not in serialized and len(serialized) < 6000


def test_empty_year_ends_are_handled(monthly_run_result):
    result = {**monthly_run_result, "views": {name: {**view, "year_end_rows": []} for name, view in monthly_run_result["views"].items()}}

    assert _facts(result)["original"]["year_ends"]["year_ends_counted"] is None


def test_the_prompt_is_a_written_briefing_with_the_numbers_in_sentences(monthly_run_result):
    facts = _facts(monthly_run_result)
    prompt = build_monthly_overview_subject(facts, 15).statistics_prompt
    gold = facts["original"]["gold"]

    assert f"{gold['total_grams']:,.4f}".rstrip("0").rstrip(".") in prompt
    assert f"is worth {gold['current_value_inr']:,.2f} rupees" in prompt
    assert "This describes the past only." in prompt and "flat 15% retail charge" in prompt
    assert "Gold was bought with this rule: each month's gold bought on" in prompt
    assert "None" not in prompt and "{" not in prompt and "[[" not in prompt


def test_the_cheapest_day_rule_is_described_as_hindsight_in_the_template_data(monthly_run_result):
    facts = _facts(monthly_run_result)

    assert facts["original"]["gold_buying_rule"].startswith("each month's gold bought on the cheapest day")


def test_without_year_ends_that_section_is_left_out(monthly_run_result):
    result = {**monthly_run_result, "views": {name: {**view, "year_end_rows": []} for name, view in monthly_run_result["views"].items()}}

    prompt = build_monthly_overview_subject(_facts(result), 15).statistics_prompt

    assert "YEAR BY YEAR" not in prompt


def test_the_template_exists_and_the_real_prompt_fits_the_small_model_budget(monthly_run_result):
    prompt = build_combined_prompt(build_monthly_overview_subject(_facts(monthly_run_result), 15))

    assert TEMPLATE_PATH.is_file()
    assert estimate_token_count(build_system_message()["content"] + prompt) < get_settings().prompt_token_budget
