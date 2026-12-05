from main.core.logging.request_context import (
    NO_REQUEST_ID,
    choose_request_id,
    generate_request_id,
    get_current_request_id,
    reset_current_request_id,
    set_current_request_id,
)


def test_generated_ids_are_unique_and_well_formed():
    first_id, second_id = generate_request_id(), generate_request_id()

    assert first_id != second_id
    assert len(first_id) == 32


def test_a_well_formed_caller_id_is_kept():
    assert choose_request_id("caller-id_12345") == "caller-id_12345"


def test_malformed_caller_ids_are_replaced():
    for bad_id in (None, "", "short", "has spaces in it!!", "x" * 65, "line\nbreak-12345"):
        chosen_id = choose_request_id(bad_id)
        assert chosen_id != bad_id
        assert len(chosen_id) == 32


def test_the_current_id_can_be_set_and_restored():
    assert get_current_request_id() == NO_REQUEST_ID

    token = set_current_request_id("abc12345")
    assert get_current_request_id() == "abc12345"

    reset_current_request_id(token)
    assert get_current_request_id() == NO_REQUEST_ID
