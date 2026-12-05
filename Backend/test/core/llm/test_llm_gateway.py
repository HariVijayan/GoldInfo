import logging

import pytest

from main.core.errors.application_errors import (
    InvalidModelResponseError,
    ModelProviderUnavailableError,
)
from main.core.llm import llm_gateway
from main.core.llm.llm_gateway import check_llm_availability, generate_model_text


def test_an_available_model_returns_its_pipeline(install_pipeline):
    pipeline = install_pipeline()

    availability = check_llm_availability("fake:1b")

    assert availability.is_available is True
    assert availability.pipeline is pipeline
    assert availability.reason is None


def test_an_unusable_model_is_an_answer_not_an_exception(install_pipeline):
    install_pipeline(unavailable_error=ModelProviderUnavailableError("Ollama is stopped."))

    availability = check_llm_availability(None)

    assert availability.is_available is False
    assert availability.pipeline is None
    assert availability.reason == "Ollama is stopped."
    assert availability.reason_code == "MODEL_PROVIDER_UNAVAILABLE"


def test_a_surprise_failure_is_contained_with_a_safe_message(install_pipeline):
    install_pipeline(unavailable_error=RuntimeError("internal-detail"))

    availability = check_llm_availability("x")

    assert availability.is_available is False
    assert availability.reason == llm_gateway.UNEXPECTED_AVAILABILITY_MESSAGE
    assert "internal-detail" not in availability.reason


def test_generate_returns_the_models_text(install_pipeline):
    pipeline = install_pipeline(reply="hello")

    assert generate_model_text(pipeline, [{"role": "user", "content": "hi"}], "test") == "hello"
    assert pipeline.received_messages == [[{"role": "user", "content": "hi"}]]


def test_generate_reraises_model_errors(install_pipeline):
    pipeline = install_pipeline(error=InvalidModelResponseError("empty"))

    with pytest.raises(InvalidModelResponseError):
        generate_model_text(pipeline, [], "test")


def test_each_model_call_is_logged_with_its_purpose(install_pipeline, tmp_path):
    from main.core.config.settings import load_settings
    from main.core.logging.system_logging import ROOT_LOGGER_NAME, configure_system_logging

    log_path = configure_system_logging(load_settings())
    pipeline = install_pipeline()

    generate_model_text(pipeline, [{"role": "user", "content": "abc"}], "unit test purpose")
    for handler in logging.getLogger(ROOT_LOGGER_NAME).handlers:
        handler.flush()
    content = log_path.read_text(encoding="utf-8")

    assert "LLM request model=fake:1b purpose=unit test purpose prompt_characters=3" in content
    assert "LLM response" in content
