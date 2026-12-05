import pytest

from main.core.llm.prompt_templates import load_prompt_template, render_prompt_template
from main.services.analysis.analysis_overview import (
    TEMPLATE_PATH,
    build_analysis_overview_facts,
    build_analysis_overview_subject,
)

ANALYSIS = {
    "unit": "INR/gram", "latest_price": 5123.456789, "previous_price": 5100.0,
    "one_session_change_pct": 0.4599, "seven_day_change_pct": -1.23456, "thirty_day_change_pct": None,
    "historical_high": 6000.987, "historical_low": 4000.1, "range_position_pct": 55.55555,
    "distance_below_high_pct": 14.6, "latest_observation_date": "2026-11-20",
    "historical_high_date": "2026-10-01", "historical_low_date": "2025-12-01",
    "period_start": "2025-11-21", "period_end": "2026-11-20", "observation_count": 250,
    "seven_day_reference_date": "2026-11-13",
}
SIGNAL = {
    "headline": {"label": "1 year"},
    "windows": [
        {"window": "1W", "label": "1 week", "rating": "Good", "difference_pct": -1.2345, "direction": "cheaper",
         "sentence": "Compared to the previous 1 week, today's price is Good for buying gold as gold is 1.2% cheaper compared to the average of that period.",
         "average_price": 5200.0},
    ],
}
NO_SIGNAL = {"headline": None, "windows": []}


def _facts(signal=SIGNAL):
    return build_analysis_overview_facts(ANALYSIS, {**ANALYSIS, "latest_price": 5891.9}, "1y", signal, signal)


def test_facts_are_rounded_final_numbers_for_both_views():
    facts = _facts()

    assert set(facts) == {"original", "retail"}
    assert facts["original"]["latest_price"] == 5123.46
    assert facts["original"]["seven_day_change_pct"] == -1.23
    assert facts["original"]["thirty_day_change_pct"] is None
    assert facts["original"]["period_description"] == "the last 1 year"
    assert facts["retail"]["latest_price"] == 5891.9


def test_facts_leave_out_reference_internals_the_model_does_not_need():
    assert "seven_day_reference_date" not in _facts()["original"]


def test_buying_signal_facts_keep_the_sentences_and_round_the_gap():
    window = _facts()["original"]["buying_signal"]["windows"][0]

    assert window["rating"] == "Good" and window["difference_pct"] == -1.23
    assert window["sentence"].startswith("Compared to the previous 1 week")
    assert "average_price" not in window  # the sentence already says what matters
    assert _facts()["original"]["buying_signal"]["headline_label"] == "1 year"


def test_the_prompt_is_a_written_briefing_with_the_numbers_in_sentences():
    subject = build_analysis_overview_subject(_facts(), 12.5)

    prompt = subject.statistics_prompt
    assert subject.view_names == ("original", "retail")
    assert "The latest price, on 20 Nov 2026, is 5,123.46 rupees per gram." in prompt
    assert "Over the last 7 days the price moved -1.23%." in prompt
    assert "flat 12.5% retail charge" in prompt
    assert "The latest retail price is 5,891.90 rupees per gram." in prompt
    assert "- Compared to the previous 1 week" in prompt
    assert "None" not in prompt and "{" not in prompt and "[[" not in prompt


def test_missing_statistics_drop_their_sentences_instead_of_saying_none():
    prompt = build_analysis_overview_subject(_facts(), 15).statistics_prompt

    assert "Over the last 30 days" not in prompt


def test_without_a_buying_signal_that_whole_section_is_left_out():
    prompt = build_analysis_overview_subject(_facts(NO_SIGNAL), 15).statistics_prompt

    assert "BUYING SIGNAL" not in prompt and "Best, Good, Okay" not in prompt


def test_the_template_file_exists_and_names_every_view():
    template = load_prompt_template(TEMPLATE_PATH)

    assert "ORIGINAL VIEW" in template and "RETAIL VIEW" in template


def test_the_real_prompt_fits_the_small_model_budget(analysis_run_result):
    from main.core.config.settings import get_settings
    from main.core.llm.overview_prompts import build_combined_prompt, build_system_message, estimate_token_count

    facts = build_analysis_overview_facts(
        analysis_run_result["analysis"], analysis_run_result["retail"]["analysis"], "1y",
        analysis_run_result["buying_signal"], analysis_run_result["retail"]["buying_signal"],
    )
    prompt = build_combined_prompt(build_analysis_overview_subject(facts, 15))

    assert estimate_token_count(build_system_message()["content"] + prompt) < get_settings().prompt_token_budget
