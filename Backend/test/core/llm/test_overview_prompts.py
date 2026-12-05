from main.core.llm.overview_prompts import (
    CHARACTERS_PER_TOKEN,
    SYSTEM_PROMPT,
    OverviewSubject,
    build_combined_prompt,
    build_single_view_prompt,
    build_system_message,
    estimate_token_count,
)

SUBJECT = OverviewSubject(
    feature_name="demo",
    view_names=("original", "retail"),
    statistics_prompt="The latest price is 100.50 rupees. Retail is 115.58 rupees.",
)


def test_system_message_forbids_new_arithmetic_advice_and_asks_for_highlights():
    message = build_system_message()

    assert message["role"] == "system"
    assert "Never calculate" in SYSTEM_PROMPT and "investment" in SYSTEM_PROMPT
    assert "Choose the two or three facts that matter" in SYSTEM_PROMPT


def test_combined_prompt_is_the_filled_template_then_the_answer_format():
    prompt = build_combined_prompt(SUBJECT)

    assert prompt.startswith("The latest price is 100.50 rupees.")
    assert "Write exactly 2 sections" in prompt
    assert prompt.index("[ORIGINAL]") < prompt.index("[RETAIL]")


def test_single_view_prompt_asks_for_one_section_without_a_marker():
    prompt = build_single_view_prompt(SUBJECT, "retail")

    assert prompt.startswith("The latest price is 100.50 rupees.")
    assert "only the overview for the RETAIL view" in prompt
    assert "Do not write a marker line" in prompt


def test_token_estimate_is_cautious_and_grows_with_length():
    assert estimate_token_count("") == 0
    assert estimate_token_count("x" * 300) == int(300 / CHARACTERS_PER_TOKEN)
    assert estimate_token_count("x" * 301) == estimate_token_count("x" * 300) + 1
