import pytest

from main.core.llm.overview_parser import parse_sectioned_answer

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
