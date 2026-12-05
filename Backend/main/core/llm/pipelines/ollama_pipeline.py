"""Pipeline for models served by a local Ollama instance."""

from __future__ import annotations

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
from main.core.llm.pipelines.base import AvailableModel, ModelPipeline

OLLAMA_PROVIDER = "ollama"

# Reasoning models (deepseek-r1, qwen3, ...) may inline their reasoning.
_REASONING_BLOCK_PATTERN = re.compile(
    r"<think>.*?</think>", flags=re.DOTALL | re.IGNORECASE
)


def strip_reasoning_blocks(model_text: str) -> str:
    return _REASONING_BLOCK_PATTERN.sub("", model_text).strip()


class OllamaPipeline(ModelPipeline):
    def __init__(self, descriptor: AvailableModel, client: ollama.Client) -> None:
        super().__init__(descriptor)
        self._client = client

    def _chat(
        self,
        messages: list[dict[str, Any]],
        options: dict[str, Any] | None = None,
        keep_alive: str | None = None,
    ) -> Any:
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
