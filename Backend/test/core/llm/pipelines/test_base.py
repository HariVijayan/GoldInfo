import pytest

from main.core.llm.pipelines.base import (
    AvailableModel,
    ModelCatalog,
    ModelPipeline,
    ProviderStatus,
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
