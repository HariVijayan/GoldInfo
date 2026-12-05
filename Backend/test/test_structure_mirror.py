"""
Guards the layout rule of this project: the test folder mirrors the main
folder exactly, with one unit test file for every code file.

main/core/errors/exception_handlers.py  ->  test/core/errors/test_exception_handlers.py
"""

from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
MAIN_ROOT = BACKEND_ROOT / "main"
TEST_ROOT = BACKEND_ROOT / "test"


def _main_code_files():
    return sorted(
        path for path in MAIN_ROOT.rglob("*.py")
        if path.name != "__init__.py" and "__pycache__" not in path.parts
    )


def test_every_main_file_has_a_unit_test_in_the_same_relative_folder():
    missing = [
        str(path.relative_to(MAIN_ROOT))
        for path in _main_code_files()
        if not (TEST_ROOT / path.relative_to(MAIN_ROOT).parent / f"test_{path.name}").exists()
    ]

    assert missing == []


def test_there_are_no_test_files_for_code_that_no_longer_exists():
    orphaned = []
    for test_file in TEST_ROOT.rglob("test_*.py"):
        relative_folder = test_file.relative_to(TEST_ROOT).parent
        if relative_folder == Path("."):
            continue  # project-level checks such as this one
        main_file = MAIN_ROOT / relative_folder / test_file.name.removeprefix("test_")
        if not main_file.exists():
            orphaned.append(str(test_file.relative_to(TEST_ROOT)))

    assert orphaned == []


def test_main_contains_only_code_and_test_only_tests():
    assert not list(MAIN_ROOT.rglob("test_*.py"))
