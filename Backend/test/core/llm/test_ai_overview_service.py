from main.core.errors.application_errors import (
    InvalidModelResponseError,
    ModelProviderUnavailableError,
)
import logging

from main.core.llm.ai_overview_service import (
    OVERVIEW_STATUS_FAILED,
    OVERVIEW_STATUS_GENERATED,
    OVERVIEW_STATUS_SKIPPED,
    OVERVIEW_STATUS_UNAVAILABLE,
    generate_ai_overview,
)
from main.core.llm.overview_prompts import OverviewSubject

SUBJECT = OverviewSubject(
    feature_name="demo",
    view_names=("original", "retail"),
    statistics_prompt="The latest price is 100.00 rupees. Retail is 115.00 rupees.",
)
FACTS = {"original": {"latest": 100.0}, "retail": {"latest": 115.0}}
GOOD_REPLY = "[ORIGINAL]\nPrice is 100.\n[RETAIL]\nRetail price is 115."


def test_a_working_model_produces_every_view(install_pipeline):
    pipeline = install_pipeline(reply=GOOD_REPLY)

    overview = generate_ai_overview(SUBJECT, FACTS, "fake:1b")

    assert overview.status == OVERVIEW_STATUS_GENERATED and overview.is_generated
    assert overview.views == {"original": "Price is 100.", "retail": "Retail price is 115."}
    assert (overview.model_id, overview.provider) == ("fake:1b", "fake")
    assert len(pipeline.received_messages) == 1  # one call writes both views
    assert overview.unverified_figures == ()


def test_unavailable_model_gives_a_reason_and_makes_no_model_call(install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))

    overview = generate_ai_overview(SUBJECT, FACTS, None)

    assert overview.status == OVERVIEW_STATUS_UNAVAILABLE
    assert overview.message == "Ollama is stopped."
    assert overview.views == {}


def test_a_failing_model_gives_a_failed_overview_not_an_exception(install_pipeline):
    install_pipeline(error=InvalidModelResponseError("The answer was empty."))

    overview = generate_ai_overview(SUBJECT, FACTS, "fake:1b")

    assert overview.status == OVERVIEW_STATUS_FAILED
    assert "The answer was empty." in overview.message
    assert overview.model_id == "fake:1b"


def test_an_unexpected_failure_is_contained(install_pipeline):
    install_pipeline(error=RuntimeError("secret detail"))

    overview = generate_ai_overview(SUBJECT, FACTS, "fake:1b")

    assert overview.status == OVERVIEW_STATUS_FAILED
    assert "secret detail" not in overview.message


def test_the_model_is_sent_the_filled_template_not_raw_statistics(install_pipeline):
    pipeline = install_pipeline(reply=GOOD_REPLY)

    generate_ai_overview(SUBJECT, FACTS, "fake:1b")

    system_message, user_message = pipeline.received_messages[0]
    assert system_message["role"] == "system"
    assert user_message["content"].startswith("The latest price is 100.00 rupees.")
    assert '"latest"' not in user_message["content"]  # no key: value statistics


def test_turned_off_skips_everything_including_the_model_check(monkeypatch):
    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked when the overview is off")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)
    reported = []

    overview = generate_ai_overview(
        SUBJECT, FACTS, "fake:1b", report_progress=lambda kind, text: reported.append((kind, text)), enabled=False
    )

    assert overview.status == OVERVIEW_STATUS_SKIPPED
    assert overview.views == {} and overview.model_id is None
    assert overview.message == "The AI Overview is turned off."
    assert reported == [("INFO", "AI Overview is turned off. Skipping the model check.")]
    assert overview.to_dict()["status"] == "skipped"


def test_a_prompt_over_the_budget_is_logged_as_a_warning_and_still_sent(install_pipeline, monkeypatch, tmp_path):
    from main.core.config.settings import load_settings, reset_settings_cache
    from main.core.logging.system_logging import ROOT_LOGGER_NAME, configure_system_logging

    monkeypatch.setattr("main.core.llm.ai_overview_service.PROMPT_TOKEN_BUDGET", 5)
    reset_settings_cache()
    log_path = configure_system_logging(load_settings())
    pipeline = install_pipeline(reply=GOOD_REPLY)

    overview = generate_ai_overview(SUBJECT, FACTS, "fake:1b")
    for handler in logging.getLogger(ROOT_LOGGER_NAME).handlers:
        handler.flush()
    log_text = log_path.read_text(encoding="utf-8")

    assert overview.is_generated and len(pipeline.received_messages) == 1
    assert "over the budget of 5" in log_text and "prompt is about" in log_text


def test_figures_from_any_view_count_as_grounded(install_pipeline):
    # The retail text mentions the original view's number 100; the prompt contained it.
    install_pipeline(reply="[ORIGINAL]\nPrice is 100.\n[RETAIL]\nRetail is 115, original was 100.")

    overview = generate_ai_overview(SUBJECT, FACTS, "fake:1b")

    assert overview.unverified_figures == ()


def test_an_unparseable_answer_triggers_one_request_per_view(install_pipeline):
    pipeline = install_pipeline(reply="Just some text without markers.")

    overview = generate_ai_overview(SUBJECT, FACTS, "fake:1b")

    assert overview.is_generated
    assert len(pipeline.received_messages) == 3
    assert overview.views["original"] == "Just some text without markers."


def test_invented_numbers_are_reported_in_the_grounding_result(install_pipeline):
    install_pipeline(reply="[ORIGINAL]\nPrice is 777.\n[RETAIL]\nRetail is 115.")

    overview = generate_ai_overview(SUBJECT, FACTS, "fake:1b")
    as_dict = overview.to_dict()

    assert overview.is_generated
    assert as_dict["grounding"]["unverified_figures"] == ["777"]
    assert as_dict["grounding"]["figures_checked"] == 2


def test_progress_is_reported_and_a_broken_listener_is_ignored(install_pipeline):
    install_pipeline(reply=GOOD_REPLY)
    reported = []

    def listener(event_type, message):
        reported.append(event_type)
        raise RuntimeError("listener bug")

    overview = generate_ai_overview(SUBJECT, FACTS, "fake:1b", report_progress=listener)

    assert overview.is_generated
    assert reported[0] == "MODEL" and reported[-1] == "SUCCESS"


def test_skipped_overview_is_reported_as_a_warning(install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Stopped."))
    reported = []

    generate_ai_overview(SUBJECT, FACTS, None, report_progress=lambda kind, text: reported.append((kind, text)))

    assert reported[-1][0] == "WARNING" and "statistics are still complete" in reported[-1][1]


def test_to_dict_has_the_documented_shape(install_pipeline):
    install_pipeline(reply=GOOD_REPLY)

    as_dict = generate_ai_overview(SUBJECT, FACTS, "fake:1b").to_dict()

    assert set(as_dict) == {
        "status", "model", "provider", "views", "message",
        "reason_code", "duration_seconds", "grounding",
    }


def test_the_kill_switch_wins_over_the_request(monkeypatch):
    from main.core.config.settings import reset_settings_cache

    def must_not_be_called(model_id):
        raise AssertionError("the model must not be checked")

    monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", must_not_be_called)
    monkeypatch.setenv("APP_AI_OVERVIEW_ENABLED", "false")
    reset_settings_cache()

    overview = generate_ai_overview(SUBJECT, FACTS, "fake:1b", enabled=True)

    assert overview.to_dict()["status"] == "skipped"
    assert overview.to_dict()["reason_code"] == "ADMIN_DISABLED"
