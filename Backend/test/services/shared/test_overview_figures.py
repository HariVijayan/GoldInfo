import math

from main.services.shared.overview_figures import round_number, round_selected, round_tree


def test_round_number_handles_missing_and_non_finite_values():
    assert round_number(None) is None
    assert round_number(True) is None
    assert round_number(math.inf) is None
    assert round_number(float("nan")) is None
    assert round_number(8123.456789) == 8123.46
    assert round_number(12.3456, 3) == 12.346


def test_round_selected_picks_keys_and_rounds_by_kind():
    source = {"price": 1.23456, "change_pct": 4.5678, "ratio": 1.23456, "grams": 1.234567, "ignored": 9}

    rounded = round_selected(
        source, rupee_keys=("price",), percent_keys=("change_pct",),
        ratio_keys=("ratio",), gram_keys=("grams",),
    )

    assert rounded == {"price": 1.23, "change_pct": 4.57, "ratio": 1.235, "grams": 1.2346}


def test_round_tree_rounds_floats_by_key_name_and_leaves_the_rest():
    tree = {
        "change_pct": 3.14159,
        "gap_points": 2.71828,
        "total_grams": 1.234567,
        "growth_ratio": 1.23456,
        "value": 1234.5678,
        "nested": [{"final_value_inr": 99.999}],
        "count": 7,
        "date": "2026-01-01",
        "none": None,
    }

    assert round_tree(tree) == {
        "change_pct": 3.14,
        "gap_points": 2.72,
        "total_grams": 1.2346,
        "growth_ratio": 1.235,
        "value": 1234.57,
        "nested": [{"final_value_inr": 100.0}],
        "count": 7,
        "date": "2026-01-01",
        "none": None,
    }
