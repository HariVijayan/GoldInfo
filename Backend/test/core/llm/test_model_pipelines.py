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
from main.core.llm import model_pipelines as registry
from main.core.llm.model_pipelines import (
    AvailableModel,
    ModelCatalog,
    ModelPipeline,
    OllamaPipeline,
    ProviderStatus,
    strip_reasoning_blocks,
)


def test_available_model_serialises_every_field():
    model = AvailableModel("qwen2.5:1.5b", "ollama", "qwen2.5:1.5b", parameter_size="1.5B", size_bytes=10)

    assert model.to_dict() == {
        "model_id": "qwen2.5:1.5b", "provider": "ollama", "display_name": "qwen2.5:1.5b",
        "parameter_size": "1.5B", "family": None, "quantization": None, "size_bytes": 10,
    }


def test_catalog_serialises_models_providers_and_warnings():
    catalog = ModelCatalog(
        models=[AvailableModel("a", "ollama", "a")],
        default_model_id="a",
        provider_statuses=[ProviderStatus("ollama", True, "1 model(s) available.")],
        warnings=["w"],
    )
    as_dict = catalog.to_dict()

    assert as_dict["default_model_id"] == "a"
    assert as_dict["models"][0]["model_id"] == "a"
    assert as_dict["providers"] == [{"provider": "ollama", "is_reachable": True, "message": "1 model(s) available."}]
    assert as_dict["warnings"] == ["w"]


def test_a_pipeline_exposes_its_descriptor_and_must_generate_text():
    with pytest.raises(TypeError):
        ModelPipeline(AvailableModel("a", "p", "a"))  # abstract

    class Minimal(ModelPipeline):
        def generate_text(self, messages):
            return "text"

    pipeline = Minimal(AvailableModel("a", "p", "a"))
    assert (pipeline.model_id, pipeline.provider) == ("a", "p")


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
    monkeypatch.setenv("APP_MODEL_CONTEXT_TOKENS", "4096")
    monkeypatch.setenv("APP_MODEL_MAX_OUTPUT_TOKENS", "300")
    monkeypatch.setenv("APP_MODEL_TEMPERATURE", "0.5")
    monkeypatch.setenv("APP_MODEL_KEEP_ALIVE", "5m")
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


def _show(capabilities=("completion",)):
    return SimpleNamespace(
        capabilities=list(capabilities) if capabilities is not None else None,
        details=SimpleNamespace(parameter_size="1.5B", family="qwen", quantization_level="Q4"),
    )


class FakeCatalogClient:
    def __init__(self, models=(), shows=None, list_error=None, show_error=None):
        self._models, self._shows = models, shows or {}
        self._list_error, self._show_error = list_error, show_error

    def list(self):
        if self._list_error:
            raise self._list_error
        return SimpleNamespace(models=[SimpleNamespace(model=name, size=5) for name in self._models])

    def show(self, model_id):
        if self._show_error:
            raise self._show_error
        if isinstance(self._shows.get(model_id), Exception):
            raise self._shows[model_id]
        return self._shows.get(model_id, _show())


def _use(monkeypatch, client):
    monkeypatch.setattr(registry, "build_ollama_client", lambda: client)


def test_default_model_comes_from_settings_when_valid(monkeypatch):
    monkeypatch.setenv("APP_DEFAULT_MODEL", "llama3.2:3b")
    from main.core.config.settings import reset_settings_cache
    reset_settings_cache()

    assert registry.get_default_model_id() == "llama3.2:3b"


def test_default_model_falls_back_when_unset_or_invalid(monkeypatch):
    assert registry.get_default_model_id() == registry.FALLBACK_DEFAULT_MODEL_ID

    monkeypatch.setenv("APP_DEFAULT_MODEL", "bad name!")
    from main.core.config.settings import reset_settings_cache
    reset_settings_cache()
    assert registry.get_default_model_id() == registry.FALLBACK_DEFAULT_MODEL_ID


def test_model_id_pattern_accepts_ollama_names_and_rejects_junk():
    for good in ("qwen2.5:1.5b", "hf.co/user/model:Q4_K_M", "llama3"):
        assert registry.MODEL_ID_PATTERN.match(good)
    for bad in ("", " spaced", "a;b", "../x", "x" * 101):
        assert not registry.MODEL_ID_PATTERN.match(bad)


def test_describe_skips_embedding_models_and_keeps_text_models():
    assert registry.describe_ollama_model("e", _show(("embedding",)), None) is None
    described = registry.describe_ollama_model("t", _show(), 9)
    assert (described.parameter_size, described.size_bytes) == ("1.5B", 9)
    assert registry.describe_ollama_model("old", _show(None), None) is not None


def test_list_models_sorts_and_filters(monkeypatch):
    client = FakeCatalogClient(["b:1", "a:1", "embed:1"], {"embed:1": _show(("embedding",))})
    _use(monkeypatch, client)

    catalog = registry.list_available_models()

    assert [model.model_id for model in catalog.models] == ["a:1", "b:1"]
    assert catalog.provider_statuses[0].is_reachable is True


def test_list_models_reports_an_unreachable_provider_without_raising(monkeypatch):
    _use(monkeypatch, FakeCatalogClient(list_error=ConnectionError("down")))

    catalog = registry.list_available_models()

    assert catalog.models == [] and catalog.provider_statuses[0].is_reachable is False


def test_list_models_survives_an_unexpected_listing_failure(monkeypatch):
    _use(monkeypatch, FakeCatalogClient(list_error=RuntimeError("odd")))

    assert registry.list_available_models().provider_statuses[0].is_reachable is False


def test_a_model_whose_details_fail_is_skipped_with_a_warning(monkeypatch):
    _use(monkeypatch, FakeCatalogClient(["ok:1", "bad:1"], {"bad:1": RuntimeError("x")}))

    catalog = registry.list_available_models()

    assert [model.model_id for model in catalog.models] == ["ok:1"]
    assert "bad:1" in catalog.warnings[0]


def test_resolve_returns_a_pipeline_for_an_installed_model(monkeypatch):
    _use(monkeypatch, FakeCatalogClient())

    pipeline = registry.resolve_pipeline("qwen2.5:1.5b")

    assert isinstance(pipeline, OllamaPipeline) and pipeline.model_id == "qwen2.5:1.5b"


def test_resolve_uses_the_default_when_none_is_requested(monkeypatch):
    _use(monkeypatch, FakeCatalogClient())

    assert registry.resolve_pipeline(None).model_id == registry.FALLBACK_DEFAULT_MODEL_ID


@pytest.mark.parametrize(
    ("client", "model_id", "expected"),
    [
        (FakeCatalogClient(), "bad name!", UnknownModelError),
        (FakeCatalogClient(show_error=ollama.ResponseError("nope", 404)), "x:1", UnknownModelError),
        (FakeCatalogClient(show_error=ollama.ResponseError("oops", 500)), "x:1", ModelProviderUnavailableError),
        (FakeCatalogClient(show_error=ConnectionError("down")), "x:1", ModelProviderUnavailableError),
        (FakeCatalogClient(shows={"e:1": _show(("embedding",))}), "e:1", UnknownModelError),
    ],
)
def test_resolve_failures_use_specific_errors(monkeypatch, client, model_id, expected):
    _use(monkeypatch, client)

    with pytest.raises(expected):
        registry.resolve_pipeline(model_id)


def test_the_client_uses_the_configured_timeout(monkeypatch):
    monkeypatch.setenv("APP_MODEL_TIMEOUT_SECONDS", "42")
    from main.core.config.settings import reset_settings_cache
    reset_settings_cache()

    assert registry.build_ollama_client()._client.timeout.read == 42


def test_a_disabled_ai_overview_lists_no_models_and_never_contacts_ollama(monkeypatch):
    from main.core.config.settings import reset_settings_cache
    from main.core.llm import model_pipelines

    def must_not_be_called():
        raise AssertionError("Ollama must not be contacted")

    monkeypatch.setattr(model_pipelines, "build_ollama_client", must_not_be_called)
    monkeypatch.setenv("APP_AI_OVERVIEW_ENABLED", "false")
    reset_settings_cache()

    catalog = model_pipelines.list_available_models().to_dict()

    assert catalog["ai_overview_enabled"] is False and catalog["models"] == []
