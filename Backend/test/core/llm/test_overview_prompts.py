import pytest

from main.core.llm.overview_prompts import (
    CHARACTERS_PER_TOKEN,
    FORMATTERS,
    OverviewSubject,
    PromptTemplateError,
    build_system_prompt,
    build_combined_prompt,
    build_single_view_prompt,
    build_system_message,
    estimate_token_count,
    load_prompt_template,
    render_prompt_template,
)


SUBJECT = OverviewSubject(
    feature_name="demo",
    view_names=("original", "retail"),
    statistics_prompt="The latest price is 100.50 rupees. Retail is 115.58 rupees.",
)


def test_system_message_forbids_new_arithmetic_advice_and_asks_for_highlights():
    message = build_system_message()

    assert message["role"] == "system"
    prompt = build_system_prompt()
    assert "Never calculate" in prompt and "investment" in prompt
    assert "Choose the two or three facts that matter" in prompt


def test_system_prompt_names_the_project_from_the_settings(monkeypatch):
    from main.core.config.settings import reset_settings_cache

    assert "You are the Gold Trends assistant" in build_system_prompt()

    monkeypatch.setenv("APP_PROJECT_NAME", "Bullion Watch")
    reset_settings_cache()

    assert "You are the Bullion Watch assistant" in build_system_prompt()


def test_system_prompt_asks_for_plain_text_only():
    prompt = build_system_prompt()

    assert "Write plain text only" in prompt and "no markdown" in prompt and "no bullet points" in prompt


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


CONTEXT = {
    "a": {
        "price": 5123.456,
        "change": -1.234,
        "missing": None,
        "day": "2026-11-05",
        "grams": 1.5,
        "flag": True,
        "inner": {"value": 7},
    },
    "rows": [{"name": "1W", "pct": 2.5}, {"name": "1M", "pct": None}],
    "empty_rows": [],
}


def _render(template: str) -> str:
    return render_prompt_template(template, CONTEXT)


@pytest.mark.parametrize(
    ("template", "expected"),
    [
        ("{a.price|rupees}", "5,123.46 rupees"),
        ("{a.price|dollars}", "5,123.46 US dollars"),
        ("{a.price|number}", "5,123.46"),
        ("{a.price|integer}", "5,123"),
        ("{a.change|signed_percent}", "-1.23%"),
        ("{a.change|percent}", "-1.23%"),
        ("{a.grams|grams}", "1.5"),
        ("{a.day|date}", "5 Nov 2026"),
        ("{a.flag|yes_no}", "yes"),
        ("{a.inner.value}", "7"),
        ("{a.day}", "2026-11-05"),
    ],
)
def test_each_format(template, expected):
    assert _render(template) == expected


def test_trimmed_percent_drops_pointless_zeros():
    assert render_prompt_template("{x|trimmed_percent}", {"x": 15.0}) == "15%"
    assert render_prompt_template("{x|trimmed_percent}", {"x": 12.5}) == "12.5%"


def test_an_optional_sentence_is_kept_when_all_its_values_exist():
    assert _render("Start. [[Change {a.change|signed_percent}.]] End.") == "Start. Change -1.23%. End."


def test_an_optional_sentence_is_dropped_when_a_value_is_missing():
    assert _render("Start. [[Hidden {a.missing|number}.]] End.") == "Start. End."


def test_an_optional_sentence_with_a_missing_parent_is_dropped_not_an_error():
    context = {"parent": None}

    assert render_prompt_template("Before. [[Has {parent.child}.]] After.", context) == "Before. After."


def test_a_missing_value_outside_an_optional_sentence_reads_not_available():
    assert _render("Value: {a.missing|number}.") == "Value: not available."


def test_lists_repeat_for_every_item_and_optional_sentences_work_inside():
    template = "{{each rows}}\n- {item.name}: [[{item.pct|percent}]]\n{{end}}"

    assert _render(template) == "- 1W: 2.50%\n- 1M:"


def test_an_empty_list_leaves_nothing_and_a_wrapping_optional_block_can_drop_it():
    assert _render("Top.\n{{each empty_rows}}\n- {item.name}\n{{end}}\nBottom.") == "Top.\n\nBottom."
    assert _render("Top. [[Heading {a.missing}\n{{each rows}}\n- {item.name}\n{{end}}]] Bottom.") == "Top. Bottom."


def test_gaps_left_by_dropped_sentences_are_tidied():
    rendered = _render("One.   [[Two {a.missing}.]]   Three.\n\n\n\nFour.")

    assert rendered == "One. Three.\n\nFour."


@pytest.mark.parametrize(
    "bad_template",
    ["{nope}", "{a.nope}", "{a.price|shouting}", "{{each a.price}}x{{end}}", "{a.day|percent}"],
)
def test_mistakes_in_a_template_raise_instead_of_producing_a_wrong_prompt(bad_template):
    with pytest.raises(PromptTemplateError):
        _render(bad_template)


def test_every_formatter_is_listed():
    assert {"text", "number", "integer", "rupees", "dollars", "percent", "signed_percent",
            "trimmed_percent", "grams", "date", "yes_no"} <= set(FORMATTERS)


def test_a_date_that_cannot_be_read_is_left_as_written():
    assert render_prompt_template("{x|date}", {"x": "next week"}) == "next week"


def test_templates_load_from_a_text_file(tmp_path):
    template_file = tmp_path / "t.txt"
    template_file.write_text("Price {a.price|rupees}.", encoding="utf-8")

    assert render_prompt_template(load_prompt_template(template_file), CONTEXT) == "Price 5,123.46 rupees."
