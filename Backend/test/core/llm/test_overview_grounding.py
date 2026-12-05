from main.core.llm.overview_grounding import (
    collect_fact_values,
    extract_figures,
    find_unverified_figures,
)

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
