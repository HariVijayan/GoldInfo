from main.services.analysis.analysis_events import ProgressEvent, create_progress_event


def test_event_carries_type_message_and_a_timestamp():
    event = create_progress_event("STEP", "Retrieving data")

    assert isinstance(event, ProgressEvent)
    assert (event.type, event.message, event.artifact) == ("STEP", "Retrieving data", None)
    assert "T" in event.timestamp


def test_event_can_carry_an_artifact():
    event = create_progress_event("ARTIFACT", "Prepared a.csv", {"filename": "a.csv"})

    assert event.artifact == {"filename": "a.csv"}
