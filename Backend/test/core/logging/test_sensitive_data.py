import json

from main.core.logging.sensitive_data import (
    MAXIMUM_LIST_ITEMS,
    MAXIMUM_STRING_CHARACTERS,
    REDACTED_TEXT,
    format_for_logging,
    is_sensitive_key,
    sanitize_for_logging,
)


def test_sensitive_keys_are_recognised_in_any_case():
    assert is_sensitive_key("Password")
    assert is_sensitive_key("user_api_key")
    assert not is_sensitive_key("retail_charge_pct")


def test_secret_values_are_redacted_at_any_depth():
    sanitized = sanitize_for_logging({"a": {"authToken": "x", "keep": 1}, "password": "p"})

    assert sanitized == {"a": {"authToken": REDACTED_TEXT, "keep": 1}, "password": REDACTED_TEXT}


def test_long_strings_and_lists_are_shortened():
    sanitized = sanitize_for_logging({"text": "x" * 2000, "items": list(range(500))})

    assert len(sanitized["text"]) < MAXIMUM_STRING_CHARACTERS + 50
    assert "2000 characters" in sanitized["text"]
    assert len(sanitized["items"]) == MAXIMUM_LIST_ITEMS + 1
    assert sanitized["items"][-1].startswith("...(")


def test_odd_values_become_text_and_deep_nesting_is_cut():
    class Odd:
        def __str__(self):
            return "odd-value"

    nested: dict = {}
    cursor = nested
    for _ in range(12):
        cursor["next"] = {}
        cursor = cursor["next"]

    assert sanitize_for_logging(Odd()) == "odd-value"
    assert "nested too deeply" in json.dumps(sanitize_for_logging(nested))
    assert sanitize_for_logging(None) is None and sanitize_for_logging(2.5) == 2.5


def test_format_for_logging_is_compact_json():
    assert format_for_logging({"a": 1, "b": [1, 2]}) == '{"a":1,"b":[1,2]}'
    assert format_for_logging({"token": "t"}) == f'{{"token":"{REDACTED_TEXT}"}}'
