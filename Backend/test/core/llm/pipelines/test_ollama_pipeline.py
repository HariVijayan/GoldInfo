from types import SimpleNamespace

import httpx
import ollama
import pytest

from main.core.errors.application_errors import (
    InvalidModelResponseError,
    ModelPipelineError,
    ModelProviderUnavailableError,
    UnknownModelError,
)
from main.core.llm.pipelines.base import AvailableModel
from main.core.llm.pipelines.ollama_pipeline import OllamaPipeline, strip_reasoning_blocks


class FakeClient:
    def __init__(self, response=None, error=None):
        self.response, self.error, self.calls = response, error, []

    def chat(self, **arguments):
        self.calls.append(arguments)
        if self.error:
            raise self.error
        return self.response


def _pipeline(client):
    return OllamaPipeline(AvailableModel("m:1b", "ollama", "m:1b"), client)


def _reply(content):
    return SimpleNamespace(message=SimpleNamespace(content=content))


def test_reasoning_blocks_are_removed():
    assert strip_reasoning_blocks("<think>hmm\nmore</think>\nAnswer") == "Answer"


def test_generate_text_returns_cleaned_text_with_a_low_temperature():
    client = FakeClient(_reply("<think>x</think> The answer. "))

    assert _pipeline(client).generate_text([{"role": "user", "content": "hi"}]) == "The answer."
    assert client.calls[0]["model"] == "m:1b"
    assert client.calls[0]["options"] == {"temperature": 0.2, "num_ctx": 8192, "num_predict": 800}
    assert client.calls[0]["keep_alive"] == "30m"


def test_model_options_follow_the_settings(monkeypatch):
    monkeypatch.setenv("GOLDINFO_MODEL_CONTEXT_TOKENS", "4096")
    monkeypatch.setenv("GOLDINFO_MODEL_MAX_OUTPUT_TOKENS", "300")
    monkeypatch.setenv("GOLDINFO_MODEL_TEMPERATURE", "0.5")
    monkeypatch.setenv("GOLDINFO_MODEL_KEEP_ALIVE", "5m")
    from main.core.config.settings import reset_settings_cache
    reset_settings_cache()
    client = FakeClient(_reply("Text."))

    _pipeline(client).generate_text([])

    assert client.calls[0]["options"] == {"temperature": 0.5, "num_ctx": 4096, "num_predict": 300}
    assert client.calls[0]["keep_alive"] == "5m"


@pytest.mark.parametrize("bad_reply", [_reply(""), _reply("<think>only</think>"),
                                       SimpleNamespace(message=SimpleNamespace(content=None)),
                                       SimpleNamespace(message=None)])
def test_unusable_answers_raise_invalid_response(bad_reply):
    with pytest.raises(InvalidModelResponseError):
        _pipeline(FakeClient(bad_reply)).generate_text([])


@pytest.mark.parametrize(
    ("raised", "expected"),
    [
        (ollama.ResponseError("missing", 404), UnknownModelError),
        (ollama.ResponseError("bad", 500), ModelPipelineError),
        (ConnectionError("down"), ModelProviderUnavailableError),
        (httpx.ReadTimeout("slow"), ModelPipelineError),
        (RuntimeError("odd"), ModelPipelineError),
    ],
)
def test_provider_failures_become_application_errors(raised, expected):
    with pytest.raises(expected) as caught:
        _pipeline(FakeClient(error=raised)).generate_text([])

    assert type(caught.value) is expected


def test_error_messages_do_not_echo_provider_internals():
    with pytest.raises(ModelPipelineError) as caught:
        _pipeline(FakeClient(error=RuntimeError("secret-host-detail"))).generate_text([])

    assert "secret-host-detail" not in caught.value.message
