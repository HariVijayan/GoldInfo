"""Model pipelines: the provider-neutral contract, the Ollama implementation,
and model discovery.

The application never talks to a model provider directly. It talks to a
ModelPipeline, and each pipeline owns everything provider specific: the
client, error translation, and cleaning of the returned text. The model has
one job in this application: write text from statistics that were already
calculated. It is never asked to fetch data, call tools, or do arithmetic.

Conversation format (shared by every pipeline): messages are plain
dictionaries, {"role": "system" | "user", "content": str}.

Ollama is the only provider today. To add another one, implement a
ModelPipeline for it, list its models in list_available_models, and return
its pipeline from resolve_pipeline. Model ids will then need a provider
prefix, because Ollama ids such as "qwen2.5:1.5b" are not namespaced.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import logging
import re
from typing import Any

import httpx
import ollama

from main.core.config.settings import get_settings
from main.core.errors.application_errors import (
    InvalidModelResponseError,
    ModelPipelineError,
    ModelProviderUnavailableError,
    UnknownModelError,
)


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
        """The model as plain data for the model list."""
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
    """Whether a model provider could be reached, and what to tell the user."""

    provider: str
    is_reachable: bool
    message: str

    def to_dict(self) -> dict[str, Any]:
        """The status as plain data."""
        return {
            "provider": self.provider,
            "is_reachable": self.is_reachable,
            "message": self.message,
        }


@dataclass(frozen=True)
class ModelCatalog:
    """The answer to the model list request: models, default, provider state and the kill switch."""

    models: list[AvailableModel]
    default_model_id: str
    provider_statuses: list[ProviderStatus]
    warnings: list[str]
    # False when the administrator has switched the AI Overview off.
    ai_overview_enabled: bool = True

    def to_dict(self) -> dict[str, Any]:
        """The catalog as plain data."""
        return {
            "ai_overview_enabled": self.ai_overview_enabled,
            "default_model_id": self.default_model_id,
            "models": [model.to_dict() for model in self.models],
            "providers": [status.to_dict() for status in self.provider_statuses],
            "warnings": list(self.warnings),
        }


class ModelPipeline(ABC):
    """One model behind one provider, with its own request handling."""

    def __init__(self, descriptor: AvailableModel) -> None:
        """Keep the description of the model this pipeline serves."""
        self.descriptor = descriptor

    @property
    def model_id(self) -> str:
        """The model's name."""
        return self.descriptor.model_id

    @property
    def provider(self) -> str:
        """The provider's name."""
        return self.descriptor.provider

    @abstractmethod
    def generate_text(self, messages: list[dict[str, Any]]) -> str:
        """Return the model's plain-text answer, cleaned and non-empty."""


OLLAMA_PROVIDER = "ollama"


# Reasoning models (deepseek-r1, qwen3, ...) may inline their reasoning.
_REASONING_BLOCK_PATTERN = re.compile(
    r"<think>.*?</think>", flags=re.DOTALL | re.IGNORECASE
)


def strip_reasoning_blocks(model_text: str) -> str:
    """Remove the thinking sections that reasoning models include."""
    return _REASONING_BLOCK_PATTERN.sub("", model_text).strip()


class OllamaPipeline(ModelPipeline):
    """The Ollama implementation: sends the chat, translates errors and cleans the answer."""

    def __init__(self, descriptor: AvailableModel, client: ollama.Client) -> None:
        """Keep the model description and the Ollama client."""
        super().__init__(descriptor)
        self._client = client

    def _chat(
        self,
        messages: list[dict[str, Any]],
        options: dict[str, Any] | None = None,
        keep_alive: str | None = None,
    ) -> Any:
        """Send one chat request and turn client errors into application errors."""
        request_arguments: dict[str, Any] = {
            "model": self.model_id,
            "messages": messages,
        }
        if options:
            request_arguments["options"] = options
        if keep_alive:
            request_arguments["keep_alive"] = keep_alive

        try:
            response = self._client.chat(**request_arguments)
        except ollama.ResponseError as exc:
            if exc.status_code == 404:
                raise UnknownModelError(
                    f"Ollama does not have model '{self.model_id}'."
                ) from exc
            raise ModelPipelineError(
                f"Ollama rejected the request for model '{self.model_id}' "
                f"(HTTP {exc.status_code})."
            ) from exc
        except ConnectionError as exc:
            raise ModelProviderUnavailableError(
                "Could not reach Ollama. Make sure it is running."
            ) from exc
        except httpx.TimeoutException as exc:
            raise ModelPipelineError(
                f"Model '{self.model_id}' took too long to answer."
            ) from exc
        except Exception as exc:
            raise ModelPipelineError(
                f"The request to model '{self.model_id}' failed."
            ) from exc

        message = getattr(response, "message", None)
        if message is None:
            raise InvalidModelResponseError(
                f"Model '{self.model_id}' returned a response without a message."
            )
        return message

    def generate_text(self, messages: list[dict[str, Any]]) -> str:
        """Return the model's cleaned, non-empty answer."""
        settings = get_settings()
        message = self._chat(
            messages,
            options={
                # Low temperature keeps the written overview close to the numbers.
                "temperature": settings.model_temperature,
                # Ollama silently cuts a prompt that does not fit its default
                # context window, so the window is always set explicitly.
                "num_ctx": settings.model_context_tokens,
                # A cap on the answer, so a rambling model cannot run until the timeout.
                "num_predict": settings.model_max_output_tokens,
            },
            keep_alive=settings.model_keep_alive,
        )

        content = getattr(message, "content", None)
        if not isinstance(content, str):
            raise InvalidModelResponseError(
                f"Model '{self.model_id}' returned a message without usable text."
            )

        cleaned_content = strip_reasoning_blocks(content)
        if not cleaned_content:
            raise InvalidModelResponseError(
                f"Model '{self.model_id}' returned an empty answer."
            )

        return cleaned_content


logger = logging.getLogger("app.models")


FALLBACK_DEFAULT_MODEL_ID = "qwen2.5:1.5b"


# Letters, digits, and the separators Ollama uses in names and tags.
MODEL_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@-]{0,99}$")


CAPABILITY_TEXT_GENERATION = "completion"


def get_default_model_id() -> str:
    """The configured default model, or the built-in fallback."""
    configured_model_id = get_settings().configured_default_model_id
    if configured_model_id and MODEL_ID_PATTERN.match(configured_model_id):
        return configured_model_id
    return FALLBACK_DEFAULT_MODEL_ID


def build_ollama_client() -> ollama.Client:
    """The host comes from OLLAMA_HOST, the library's own setting."""

    settings = get_settings()
    # Every contact with Ollama starts here, so this is where the kill switch
    # holds, whatever a caller or a request asks for.
    if not settings.ai_overview_enabled:
        raise ModelProviderUnavailableError("The AI Overview is disabled by the administrator.")
    return ollama.Client(timeout=settings.model_timeout_seconds)


def describe_ollama_model(
    model_id: str,
    show_response,
    size_bytes: int | None,
) -> AvailableModel | None:
    """Return None for models that cannot generate text (embedders)."""

    capabilities = getattr(show_response, "capabilities", None)

    # Servers that predate capability reporting give None. Treat those
    # models as text generators, which always works.
    if capabilities is not None and CAPABILITY_TEXT_GENERATION not in capabilities:
        return None

    details = getattr(show_response, "details", None)

    return AvailableModel(
        model_id=model_id,
        provider=OLLAMA_PROVIDER,
        display_name=model_id,
        parameter_size=getattr(details, "parameter_size", None),
        family=getattr(details, "family", None),
        quantization=getattr(details, "quantization_level", None),
        size_bytes=size_bytes,
    )


def _build_unreachable_catalog(default_model_id: str, message: str) -> ModelCatalog:
    """The model list to return when Ollama cannot be used."""
    return ModelCatalog(
        models=[],
        default_model_id=default_model_id,
        provider_statuses=[ProviderStatus(OLLAMA_PROVIDER, False, message)],
        warnings=[],
    )


def list_available_models() -> ModelCatalog:
    """List installed models. Never raises when Ollama is down."""

    default_model_id = get_default_model_id()
    if not get_settings().ai_overview_enabled:
        return ModelCatalog([], default_model_id, [], [], ai_overview_enabled=False)

    client = build_ollama_client()
    warnings: list[str] = []

    try:
        listing = client.list()
    except ConnectionError:
        return _build_unreachable_catalog(
            default_model_id, "Could not reach Ollama. Make sure it is running."
        )
    except Exception:
        logger.exception("Listing Ollama models failed")
        return _build_unreachable_catalog(
            default_model_id, "Ollama could not list its models."
        )

    available_models: list[AvailableModel] = []

    for listed_model in listing.models:
        model_id = listed_model.model
        if not model_id:
            continue

        try:
            show_response = client.show(model_id)
        except Exception as exc:
            logger.warning("Skipping model %s: %s", model_id, exc)
            warnings.append(
                f"Model '{model_id}' was skipped because its details "
                "could not be read."
            )
            continue

        model = describe_ollama_model(
            model_id, show_response, getattr(listed_model, "size", None)
        )
        if model is not None:
            available_models.append(model)

    available_models.sort(key=lambda model: model.display_name.lower())

    return ModelCatalog(
        models=available_models,
        default_model_id=default_model_id,
        provider_statuses=[
            ProviderStatus(
                OLLAMA_PROVIDER,
                True,
                f"{len(available_models)} model(s) available.",
            )
        ],
        warnings=warnings,
    )


def resolve_pipeline(model_id: str | None) -> ModelPipeline:
    """
    Build the pipeline for one model.

    Raises UnknownModelError for an invalid, missing, or non-chat model and
    ModelProviderUnavailableError when Ollama cannot be reached.
    """

    requested_model_id = (model_id or get_default_model_id()).strip()

    if not MODEL_ID_PATTERN.match(requested_model_id):
        raise UnknownModelError(
            "The model name is not valid. Use the name shown in the model list."
        )

    client = build_ollama_client()

    try:
        show_response = client.show(requested_model_id)
    except ollama.ResponseError as exc:
        if exc.status_code == 404:
            raise UnknownModelError(
                f"Model '{requested_model_id}' is not installed in Ollama. "
                f"Install it with: ollama pull {requested_model_id}"
            ) from exc
        raise ModelProviderUnavailableError(
            f"Ollama could not describe model '{requested_model_id}' "
            f"(HTTP {exc.status_code})."
        ) from exc
    except ConnectionError as exc:
        raise ModelProviderUnavailableError(
            "Could not reach Ollama. Make sure it is running."
        ) from exc

    descriptor = describe_ollama_model(requested_model_id, show_response, size_bytes=None)

    if descriptor is None:
        raise UnknownModelError(
            f"Model '{requested_model_id}' cannot generate text, so it "
            "cannot write an overview."
        )

    return OllamaPipeline(descriptor, client)
