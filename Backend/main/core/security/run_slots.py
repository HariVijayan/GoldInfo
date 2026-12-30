"""A cap on how many analysis runs may work at the same time, across all callers."""

from __future__ import annotations

import threading
from typing import Callable

from main.core.errors.application_errors import ServerBusyError

_lock = threading.Lock()
_maximum_runs = 4
_active_runs = 0


def configure_run_slots(maximum_runs: int) -> None:
    """Set the cap and forget earlier runs. Called when the application is built."""

    global _maximum_runs, _active_runs
    with _lock:
        _maximum_runs = maximum_runs
        _active_runs = 0


def acquire_run_slot() -> Callable[[], None]:
    """Take a slot and return the function that frees it. Raises ServerBusyError when full."""

    global _active_runs
    with _lock:
        if _active_runs >= _maximum_runs:
            raise ServerBusyError("The server is busy. Please try again in a moment.")
        _active_runs += 1

    is_released = False

    def release() -> None:
        """Free the slot; calling it again does nothing."""

        nonlocal is_released
        global _active_runs
        with _lock:
            if not is_released:
                is_released = True
                _active_runs = max(_active_runs - 1, 0)

    return release
