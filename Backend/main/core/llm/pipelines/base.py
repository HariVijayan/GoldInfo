"""
Provider-neutral contracts for language-model pipelines.

The application never talks to a model provider directly. It talks to a
ModelPipeline, and each pipeline owns everything provider specific: the
client, error translation, and cleaning of the returned text.

The model has one job in this application: write text from statistics that
were already calculated. It is never asked to fetch data, call tools, or do
arithmetic.

Conversation format (shared by every pipeline)
----------------------------------------------
Messages are plain dictionaries: {"role": "system" | "user", "content": str}
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class AvailableModel:
    """One selectable model, as shown in the UI model picker."""

    model_id: str
    provider: str
    display_name: str
    parameter_size: str | None = None
    family: str | None = None
    quantization: str | None = None
    size_bytes: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "model_id": self.model_id,
            "provider": self.provider,
            "display_name": self.display_name,
            "parameter_size": self.parameter_size,
            "family": self.family,
            "quantization": self.quantization,
            "size_bytes": self.size_bytes,
        }


@dataclass(frozen=True)
class ProviderStatus:
    provider: str
    is_reachable: bool
    message: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "is_reachable": self.is_reachable,
            "message": self.message,
        }


@dataclass(frozen=True)
class ModelCatalog:
    models: list[AvailableModel]
    default_model_id: str
    provider_statuses: list[ProviderStatus]
    warnings: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "default_model_id": self.default_model_id,
            "models": [model.to_dict() for model in self.models],
            "providers": [status.to_dict() for status in self.provider_statuses],
            "warnings": list(self.warnings),
        }


class ModelPipeline(ABC):
    """One model behind one provider, with its own request handling."""

    def __init__(self, descriptor: AvailableModel) -> None:
        self.descriptor = descriptor

    @property
    def model_id(self) -> str:
        return self.descriptor.model_id

    @property
    def provider(self) -> str:
        return self.descriptor.provider

    @abstractmethod
    def generate_text(self, messages: list[dict[str, Any]]) -> str:
        """Return the model's plain-text answer, cleaned and non-empty."""
