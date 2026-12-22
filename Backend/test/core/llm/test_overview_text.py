import pytest

from main.core.llm.overview_text import (
    clean_overview_text,
    collect_fact_values,
    extract_figures,
    find_unverified_figures,
    parse_sectioned_answer,
)


VIEWS = ("original", "retail")


def test_plain_markers_split_into_sections():
    answer = "[ORIGINAL]\nFirst text.\nMore.\n[RETAIL]\nSecond text."

    assert parse_sectioned_answer(answer, VIEWS) == {
        "original": "First text.\nMore.",
        "retail": "Second text.",
    }


@pytest.mark.parametrize(
    "marker_style",
    ["**ORIGINAL**", "## Original", "Original:", "[Original price]", "ORIGINAL VIEW", "- **Retail**"],
)
def test_decorated_markers_are_recognised(marker_style):
    original_marker = marker_style.replace("Retail", "Original").replace("RETAIL", "ORIGINAL")
    retail_marker = marker_style.replace("Original", "Retail").replace("ORIGINAL", "RETAIL")
    answer = f"{original_marker}\nAlpha\n{retail_marker}\nBeta"

    parsed = parse_sectioned_answer(answer, VIEWS)

    assert parsed == {"original": "Alpha", "retail": "Beta"}


def test_missing_or_empty_sections_return_none():
    assert parse_sectioned_answer("[ORIGINAL]\nOnly one", VIEWS) is None
    assert parse_sectioned_answer("[ORIGINAL]\n[RETAIL]\nText", VIEWS) is None
    assert parse_sectioned_answer("No markers at all", VIEWS) is None


def test_ordinary_sentences_are_not_mistaken_for_markers():
    answer = "[ORIGINAL]\nThe original price rose a lot this year.\n[RETAIL]\nRetail too."

    assert parse_sectioned_answer(answer, VIEWS)["original"] == "The original price rose a lot this year."


FACTS = {
    "latest": 8123.45,
    "change_pct": -12.34,
    "period_start": "2024-05-03",
    "series": [{"year": 2020, "gain": 4.5}],
    "flag": True,
    "missing": None,
}


def test_figures_are_extracted_as_written_and_as_values():
    assert extract_figures("Up 12.5% to ₹8,123.45 in 2025.") == [
        ("12.5", 12.5), ("8,123.45", 8123.45), ("2025", 2025.0),
    ]


def test_fact_values_include_nested_numbers_and_dates_but_not_booleans():
    values = collect_fact_values(FACTS)

    assert {8123.45, 12.34, 2024.0, 5.0, 3.0, 2020.0, 4.5} <= values
    assert 1.0 not in values


def test_figures_copied_from_the_statistics_are_verified():
    text = "The price is 8,123.45 and fell 12.34 percent since 3 May 2024."

    assert find_unverified_figures(text, FACTS) == ([], 4)


def test_rounded_figures_and_dropped_signs_are_tolerated():
    unverified, _ = find_unverified_figures("About 8,123 rupees, down 12.3 percent.", FACTS)

    assert unverified == []


def test_a_made_up_figure_is_reported_once():
    unverified, checked = find_unverified_figures("It hit 9,999 and again 9,999, then 4.5.", FACTS)

    assert unverified == ["9,999"]
    assert checked == 3


def test_text_without_numbers_has_nothing_to_check():
    assert find_unverified_figures("Prices moved a little.", FACTS) == ([], 0)


# ---------------------------------------------------------------------------
# Removing markdown styling
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("styled", "plain"),
    [
        ("**Gold** is up.", "Gold is up."),
        ("__Gold__ is up.", "Gold is up."),
        ("Gold is *quite* firm.", "Gold is quite firm."),
        ("Gold is _quite_ firm.", "Gold is quite firm."),
        ("***Very*** firm.", "Very firm."),
        ("It sits at `55%` of the range.", "It sits at 55% of the range."),
        ("See [the chart](http://example.com/x) now.", "See the chart now."),
        ("Chart: ![a chart](http://example.com/x.png) here.", "Chart: a chart here."),
        ("Gold is firm. 📈✅", "Gold is firm."),
        ("It has **unclosed bold and __x__.", "It has unclosed bold and x."),
    ],
)
def test_inline_styling_is_removed_and_the_words_kept(styled, plain):
    assert clean_overview_text(styled) == plain


def test_headings_and_label_only_lines_are_dropped():
    answer = "### Overview\n**Summary:**\nGold is at 5,123.46 rupees.\n## Details\nIt moved 1.2%."

    assert clean_overview_text(answer) == "Gold is at 5,123.46 rupees.\n\nIt moved 1.2%."


def test_bullets_and_numbered_items_become_sentences_in_one_paragraph():
    answer = "Highlights:\n* The price rose 1.2% in a week\n- It sits near the high.\n1. See the range\n2) Done"

    assert clean_overview_text(answer) == (
        "Highlights: The price rose 1.2% in a week. It sits near the high. See the range. Done."
    )


def test_rules_quotes_code_fences_and_tables_are_flattened():
    answer = "---\n> A quoted line\n```\nsome code\n```\n| Window | Rating |\n|---|---|\n| 1W | Good |"

    cleaned = clean_overview_text(answer)

    assert cleaned == "A quoted line some code Window, Rating\n\n1W, Good"
    assert "|" not in cleaned and "`" not in cleaned and ">" not in cleaned


def test_blank_lines_keep_paragraphs_apart_and_single_lines_join():
    assert clean_overview_text("First line\nsame paragraph.\n\nSecond paragraph.") == (
        "First line same paragraph.\n\nSecond paragraph."
    )


def test_plain_text_passes_through_unchanged():
    plain = "Gold closed at 5,123.46 rupees per gram.\n\nIt moved +1.20% over 30 days (5 * 3 is not markdown)."

    assert clean_overview_text(plain) == plain


def test_words_with_underscores_and_numbers_are_not_mistaken_for_styling():
    assert clean_overview_text("The snake_case_name stays. So does 2026-11-20.") == (
        "The snake_case_name stays. So does 2026-11-20."
    )


def test_a_rupee_sign_and_arrows_survive_emoji_removal():
    assert clean_overview_text("Price ₹5,123 → ₹5,200 📈") == "Price ₹5,123 → ₹5,200"


def test_nothing_readable_gives_an_empty_string():
    assert clean_overview_text("### \n**Only a heading**\n---\n") == ""
    assert clean_overview_text("") == ""
