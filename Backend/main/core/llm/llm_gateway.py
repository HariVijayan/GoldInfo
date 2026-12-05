"""
The single door to the language model.

Every part of the application that needs a model goes through here:

* check_llm_availability: is a usable model reachable right now? Never
  raises; the answer says why when it is not.
* generate_model_text: send one conversation and get the text back. Logs the
  model, the purpose, the prompt size and the time taken, so every model
  call can be found in the system log.

Nothing else imports the provider pipelines for generation.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any

from main.core.errors.application_errors import ModelPipelineError
from main.core.llm.pipelines.base import ModelPipeline
from main.core.llm.pipelines.registry import resolve_pipeline

logger = logging.getLogger("goldinfo.llm")

UNEXPECTED_AVAILABILITY_MESSAGE = (
    "The AI model could not be reached because of an unexpected problem."
)


@dataclass(frozen=True)
class LlmAvailability:
    """Whether a model can be used, and the safe reason when it cannot."""

    is_available: bool
    pipeline: ModelPipeline | None = None
    reason_code: str | None = None
    reason: str | None = None


def check_llm_availability(requested_model_id: str | None) -> LlmAvailability:
    """Resolve the model. Never raises: an unusable model is an answer."""

    try:
        pipeline = resolve_pipeline(requested_model_id)
    except ModelPipelineError as exc:
        logger.warning(
            "AI model unavailable (requested=%s, %s): %s",
            requested_model_id or "default",
            exc.error_code,
            exc.message,
        )
        return LlmAvailability(
            is_available=False, reason_code=exc.error_code, reason=exc.message
        )
    except Exception:
        logger.exception(
            "Unexpected failure while checking the AI model (requested=%s)",
            requested_model_id or "default",
        )
        return LlmAvailability(
            is_available=False,
            reason_code="MODEL_CHECK_FAILED",
            reason=UNEXPECTED_AVAILABILITY_MESSAGE,
        )

    logger.info(
        "AI model available: %s (%s)", pipeline.model_id, pipeline.provider
    )
    return LlmAvailability(is_available=True, pipeline=pipeline)


def generate_model_text(
    pipeline: ModelPipeline,
    messages: list[dict[str, Any]],
    purpose: str,
) -> str:
    """One model call. Raises ModelPipelineError subclasses on failure."""

    prompt_characters = sum(len(str(message.get("content", ""))) for message in messages)
    logger.info(
        "LLM request model=%s purpose=%s prompt_characters=%d",
        pipeline.model_id,
        purpose,
        prompt_characters,
    )
    logger.debug("LLM prompt for %s: %s", purpose, messages)

    started_at = time.perf_counter()
    try:
        generated_text = pipeline.generate_text(messages)
    except ModelPipelineError as exc:
        logger.warning(
            "LLM request failed model=%s purpose=%s after %.1fs (%s): %s",
            pipeline.model_id,
            purpose,
            time.perf_counter() - started_at,
            exc.error_code,
            exc.message,
        )
        raise

    logger.info(
        "LLM response model=%s purpose=%s characters=%d duration_s=%.1f",
        pipeline.model_id,
        purpose,
        len(generated_text),
        time.perf_counter() - started_at,
    )
    logger.debug("LLM answer for %s: %s", purpose, generated_text)
    return generated_text
