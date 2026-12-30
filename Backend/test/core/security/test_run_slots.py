import pytest

from main.core.errors.application_errors import ServerBusyError
from main.core.security import run_slots


def test_slots_are_capped_and_freed_once():
    run_slots.configure_run_slots(2)
    first = run_slots.acquire_run_slot()
    run_slots.acquire_run_slot()
    with pytest.raises(ServerBusyError) as caught:
        run_slots.acquire_run_slot()
    assert caught.value.http_status_code == 429

    first()
    first()  # a second release must not free another slot
    run_slots.acquire_run_slot()
    with pytest.raises(ServerBusyError):
        run_slots.acquire_run_slot()
