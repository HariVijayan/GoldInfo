import logging

from main.core.config.settings import load_settings
from main.core.logging.request_context import reset_current_request_id, set_current_request_id
from main.core.logging.system_logging import (
    ROOT_LOGGER_NAME,
    configure_system_logging,
    shutdown_system_logging,
)


def _flush(logger_name=ROOT_LOGGER_NAME):
    for handler in logging.getLogger(logger_name).handlers:
        handler.flush()


def test_lines_go_to_systemlog_txt_with_the_request_id(tmp_path):
    log_path = configure_system_logging(load_settings())
    token = set_current_request_id("req-for-test-1")
    try:
        logging.getLogger("goldinfo.test").warning("something happened")
    finally:
        reset_current_request_id(token)
    _flush()

    content = log_path.read_text(encoding="utf-8")
    assert log_path.name == "systemlog.txt"
    assert "WARNING" in content and "goldinfo.test" in content
    assert "req=req-for-test-1" in content and "something happened" in content


def test_configuring_twice_does_not_duplicate_lines():
    configure_system_logging(load_settings())
    log_path = configure_system_logging(load_settings())
    logging.getLogger("goldinfo.test").info("only once")
    _flush()

    assert log_path.read_text(encoding="utf-8").count("only once") == 1


def test_the_level_setting_filters_lower_levels(monkeypatch):
    monkeypatch.setenv("GOLDINFO_LOG_LEVEL", "WARNING")
    log_path = configure_system_logging(load_settings())
    logging.getLogger("goldinfo.test").info("hidden")
    logging.getLogger("goldinfo.test").error("shown")
    _flush()

    content = log_path.read_text(encoding="utf-8")
    assert "hidden" not in content and "shown" in content


def test_the_file_rotates_by_size(monkeypatch):
    monkeypatch.setenv("GOLDINFO_LOG_MAX_BYTES", "400")
    monkeypatch.setenv("GOLDINFO_LOG_BACKUP_COUNT", "2")
    log_path = configure_system_logging(load_settings())
    for line_number in range(40):
        logging.getLogger("goldinfo.test").info("filler line %d with some padding text", line_number)
    _flush()

    assert (log_path.parent / "systemlog.txt.1").exists()


def test_an_unwritable_folder_falls_back_to_the_console(tmp_path, monkeypatch):
    blocking_file = tmp_path / "not-a-folder"
    blocking_file.write_text("x")
    monkeypatch.setenv("GOLDINFO_LOG_DIRECTORY", str(blocking_file / "logs"))

    assert configure_system_logging(load_settings()) is None
    logging.getLogger("goldinfo.test").info("still works")


def test_shutdown_removes_the_handlers():
    configure_system_logging(load_settings())
    shutdown_system_logging()

    remaining_types = {type(handler).__name__ for handler in logging.getLogger(ROOT_LOGGER_NAME).handlers}
    assert "RotatingFileHandler" not in remaining_types
    assert "StreamHandler" not in remaining_types
