import logging

from main.core.config.settings import load_settings
from main.core.logging.system_logging import ROOT_LOGGER_NAME, configure_system_logging
from main.services.shared.run_progress import ProgressEvent, RunProgress, create_progress_event


def _artifact(filename="a.csv", row_count=3):
    return {"filename": filename, "media_type": "text/csv", "description": "d", "row_count": row_count, "content": "x"}


def test_event_carries_type_message_and_a_timestamp():
    event = create_progress_event("STEP", "Retrieving data")

    assert isinstance(event, ProgressEvent)
    assert (event.type, event.message, event.artifact) == ("STEP", "Retrieving data", None)
    assert "T" in event.timestamp


def test_event_can_carry_an_artifact():
    event = create_progress_event("ARTIFACT", "Prepared a.csv", {"filename": "a.csv"})

    assert event.artifact == {"filename": "a.csv"}


def test_emit_hands_the_event_to_the_handler_and_the_system_log():
    received = []
    log_path = configure_system_logging(load_settings())
    progress = RunProgress("run-123", received.append)

    progress.emit("STEP", "Training the models")
    for handler in logging.getLogger(ROOT_LOGGER_NAME).handlers:
        handler.flush()

    assert [(event.type, event.message) for event in received] == [("STEP", "Training the models")]
    assert "run=run-123 STEP Training the models" in log_path.read_text(encoding="utf-8")


def test_emit_without_a_handler_still_works():
    RunProgress("run-1").emit("INFO", "Quiet run")


def test_a_failing_handler_never_breaks_the_run():
    def broken_handler(event):
        raise RuntimeError("listener bug")

    progress = RunProgress("run-1", broken_handler)

    progress.emit("STEP", "Still fine")
    progress.keep(_artifact())

    assert "a.csv" in progress.artifact_files


def test_keep_stores_the_file_and_reports_it_with_its_row_count():
    received = []
    progress = RunProgress("run-1", received.append)

    progress.keep(_artifact("a.csv", 3))
    progress.keep(_artifact("report.txt", None))

    assert [event.message for event in received] == ["Prepared a.csv (3 rows)", "Prepared report.txt"]
    assert all(event.type == "ARTIFACT" and event.artifact for event in received)
    assert list(progress.artifact_files) == ["a.csv", "report.txt"]


def test_keeping_a_file_again_replaces_it_in_place_and_uses_a_custom_message():
    received = []
    progress = RunProgress("run-1", received.append)
    progress.keep(_artifact("a.csv"))
    progress.keep(_artifact("b.csv"))

    progress.keep({**_artifact("a.csv"), "content": "newer"}, "Updated a.csv")

    assert list(progress.artifact_files) == ["a.csv", "b.csv"]  # position kept
    assert progress.artifact_files["a.csv"]["content"] == "newer"
    assert received[-1].message == "Updated a.csv"


def test_metadata_lists_every_file_in_order():
    progress = RunProgress("run-1")
    progress.keep(_artifact("a.csv"))
    progress.keep(_artifact("b.csv"))

    metadata = progress.metadata()

    assert metadata["file_count"] == 2 and [f["filename"] for f in metadata["files"]] == ["a.csv", "b.csv"]
