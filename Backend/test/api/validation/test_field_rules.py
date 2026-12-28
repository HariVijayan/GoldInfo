from main.api.validation import field_rules as rules


def test_values_of_the_wrong_type_or_range_are_refused():
    assert rules.number(0, 10)(5) is None
    assert all(rules.number(0, 10)(bad) for bad in ("5", True, -1, 11, float("nan"), None))
    assert rules.whole_number(1, 25)(3) is None and rules.whole_number(1, 25)(3.0)
    assert rules.iso_date("2026-01-31") is None
    assert all(rules.iso_date(bad) for bad in ("2026-02-30", "20260131", "2026-01-31T00:00:00", 5))
    assert rules.one_of(["1y"])("1Y") and rules.boolean("true")
