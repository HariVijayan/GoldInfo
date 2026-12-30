"""
Builds the AI Overview for any tab, after its statistics are final.

The order of work for every feature is:

    process the data  ->  check the model is available  ->  write the overview

This service is the last two steps. It never raises: when no model can be
reached, or the model fails, the result says so ("unavailable" or "failed")
and the feature returns its statistics without an overview. A model problem
must never decide whether the API answers.

The overview can also be turned off by the user. Then no model is checked
or called at all (status "skipped") and only the statistics are delivered.

One model call writes every view (original and retail). If the model ignores
the section format, each view is requested separately.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping

from main.core.config.settings import get_settings
from main.core.errors.application_errors import InvalidModelResponseError, ModelPipelineError
from main.core.llm.llm_gateway import check_llm_availability, generate_model_text
from main.core.llm.overview_text import (
    clean_overview_text,
    find_unverified_figures,
    parse_sectioned_answer,
)
from main.core.llm.overview_prompts import (
    OverviewSubject,
    build_combined_prompt,
    build_single_view_prompt,
    build_system_message,
    estimate_token_count,
)
from main.core.llm.model_pipelines import ModelPipeline

logger = logging.getLogger("app.overview")

OVERVIEW_STATUS_GENERATED = "generated"
OVERVIEW_STATUS_UNAVAILABLE = "unavailable"
OVERVIEW_STATUS_FAILED = "failed"
OVERVIEW_STATUS_SKIPPED = "skipped"

SKIPPED_OVERVIEW_MESSAGE = "The AI Overview is turned off."

FAILED_OVERVIEW_MESSAGE = "The AI Overview could not be written. {detail}"
UNEXPECTED_FAILURE_DETAIL = "An unexpected problem occurred."

# Reports a progress step: (event type, message). Used by the live analysis stream.
ProgressReporter = Callable[[str, str], None]


@dataclass(frozen=True)
class AiOverview:
    """The outcome of one overview attempt: the text per view, or why there is none."""

    status: str
    model_id: str | None = None
    provider: str | None = None
    # View name -> overview text. Empty unless the overview was generated.
    views: dict[str, str] = field(default_factory=dict)
    # Why there is no overview, in words safe to show.
    message: str | None = None
    reason_code: str | None = None
    duration_seconds: float | None = None
    figures_checked: int = 0
    unverified_figures: tuple[str, ...] = ()

    @property
    def is_generated(self) -> bool:
        """Whether text was actually written."""
        return self.status == OVERVIEW_STATUS_GENERATED

    def to_dict(self) -> dict[str, Any]:
        """The outcome as it appears in responses."""
        return {
            "status": self.status,
            "model": self.model_id,
            "provider": self.provider,
            "views": dict(self.views),
            "message": self.message,
            "reason_code": self.reason_code,
            "duration_seconds": self.duration_seconds,
            "grounding": {
                "figures_checked": self.figures_checked,
                "unverified_figures": list(self.unverified_figures),
            },
        }


# A prompt estimated above this is logged as a warning: a small model may then
# answer slowly or not at all.
PROMPT_TOKEN_BUDGET = 4000

ADMIN_DISABLED_CODE = "ADMIN_DISABLED"
ADMIN_DISABLED_MESSAGE = "The AI Overview is disabled by the administrator."


def _log_prompt_size(subject: OverviewSubject, combined_prompt: str) -> None:
    """Log the estimated prompt size and warn when it is large."""
    settings = get_settings()
    estimated_tokens = estimate_token_count(build_system_message()["content"] + combined_prompt)
    logger.info(
        "%s prompt is about %d tokens (budget %d, context window %d)",
        subject.feature_name,
        estimated_tokens,
        PROMPT_TOKEN_BUDGET,
        settings.model_context_tokens,
    )
    if estimated_tokens > PROMPT_TOKEN_BUDGET:
        logger.warning(
            "%s prompt (about %d tokens) is over the budget of %d. A small "
            "model may answer slowly or not at all. Shorten its template.",
            subject.feature_name,
            estimated_tokens,
            PROMPT_TOKEN_BUDGET,
        )


def _write_view_texts(
    pipeline: ModelPipeline,
    subject: OverviewSubject,
    report_progress: ProgressReporter,
) -> dict[str, str]:
    """Ask the model for all views at once, or one by one if that fails."""
    combined_prompt = build_combined_prompt(subject)
    _log_prompt_size(subject, combined_prompt)

    combined_answer = generate_model_text(
        pipeline,
        [build_system_message(), {"role": "user", "content": combined_prompt}],
        purpose=f"{subject.feature_name} overview (all views)",
    )

    parsed_views = parse_sectioned_answer(combined_answer, subject.view_names)
    if parsed_views is not None:
        # Markdown styling (bold, headings, bullets) is removed from every section.
        cleaned_views = {name: clean_overview_text(text) for name, text in parsed_views.items()}
        if all(cleaned_views.values()):
            return cleaned_views

    report_progress(
        "WARNING",
        f"Model '{pipeline.model_id}' did not return every section in one "
        "answer. Requesting each view separately.",
    )

    separate_views: dict[str, str] = {}
    for view_name in subject.view_names:
        separate_answer = generate_model_text(
            pipeline,
            [
                build_system_message(),
                {
                    "role": "user",
                    "content": build_single_view_prompt(subject, view_name),
                },
            ],
            purpose=f"{subject.feature_name} overview ({view_name} view)",
        )
        cleaned_answer = clean_overview_text(separate_answer)
        if not cleaned_answer:
            raise InvalidModelResponseError(
                f"Model '{pipeline.model_id}' returned no readable text for the {view_name} view."
            )
        separate_views[view_name] = cleaned_answer
    return separate_views


def _check_figures(
    subject: OverviewSubject,
    view_texts: Mapping[str, str],
    facts_by_view: Mapping[str, Mapping[str, Any]],
) -> tuple[int, tuple[str, ...]]:
    """List figures in the written text that the statistics do not support."""
    total_checked = 0
    unverified: list[str] = []

    # The prompt contains every view's numbers, so a figure from any view is fine.
    for view_text in view_texts.values():
        unverified_in_view, checked_in_view = find_unverified_figures(
            view_text, facts_by_view
        )
        total_checked += checked_in_view
        unverified.extend(
            figure for figure in unverified_in_view if figure not in unverified
        )

    if unverified:
        logger.warning(
            "%s overview contains %d figure(s) not found in the statistics: %s",
            subject.feature_name,
            len(unverified),
            ", ".join(unverified),
        )
    return total_checked, tuple(unverified)


def generate_ai_overview(
    subject: OverviewSubject,
    facts_by_view: Mapping[str, Mapping[str, Any]],
    requested_model_id: str | None,
    report_progress: ProgressReporter | None = None,
    enabled: bool = True,
) -> AiOverview:
    """
    Check the model, write the overview. Never raises.

    facts_by_view is used only to verify the written figures afterwards; the
    model is sent subject.statistics_prompt. With enabled=False nothing
    about the model is checked or called.
    """

    def report(event_type: str, message: str) -> None:
        """Send a progress message without letting a listener break the run."""
        if report_progress is None:
            return
        try:
            report_progress(event_type, message)
        except Exception:  # noqa: BLE001 - a listener must not break the run
            logger.exception("The progress listener failed")

    # The kill switch wins over the request: no model is checked or called.
    if not get_settings().ai_overview_enabled:
        report("INFO", ADMIN_DISABLED_MESSAGE)
        return AiOverview(
            status=OVERVIEW_STATUS_SKIPPED,
            message=ADMIN_DISABLED_MESSAGE,
            reason_code=ADMIN_DISABLED_CODE,
        )

    if not enabled:
        report("INFO", "AI Overview is turned off. Skipping the model check.")
        logger.info("%s AI overview turned off, no model checked", subject.feature_name)
        return AiOverview(
            status=OVERVIEW_STATUS_SKIPPED, message=SKIPPED_OVERVIEW_MESSAGE
        )

    started_at = time.perf_counter()

    report("MODEL", "Statistics are final. Checking whether an AI model is available.")
    availability = check_llm_availability(requested_model_id)

    if not availability.is_available or availability.pipeline is None:
        report(
            "WARNING",
            f"AI Overview skipped. {availability.reason} "
            "The statistics are still complete.",
        )
        return AiOverview(
            status=OVERVIEW_STATUS_UNAVAILABLE,
            message=availability.reason,
            reason_code=availability.reason_code,
        )

    pipeline = availability.pipeline
    report(
        "MODEL",
        f"Asking '{pipeline.model_id}' to summarize the final statistics "
        + ("(original and retail views in one request)." if len(subject.view_names) > 1 else "(one request)."),
    )

    try:
        view_texts = _write_view_texts(pipeline, subject, report)
    except ModelPipelineError as exc:
        failure_message = FAILED_OVERVIEW_MESSAGE.format(detail=exc.message)
        report("WARNING", f"{failure_message} The statistics are still complete.")
        return AiOverview(
            status=OVERVIEW_STATUS_FAILED,
            model_id=pipeline.model_id,
            provider=pipeline.provider,
            message=failure_message,
            reason_code=exc.error_code,
            duration_seconds=round(time.perf_counter() - started_at, 1),
        )
    except Exception:
        logger.exception("Unexpected failure while writing the %s overview", subject.feature_name)
        failure_message = FAILED_OVERVIEW_MESSAGE.format(detail=UNEXPECTED_FAILURE_DETAIL)
        report("WARNING", f"{failure_message} The statistics are still complete.")
        return AiOverview(
            status=OVERVIEW_STATUS_FAILED,
            model_id=pipeline.model_id,
            provider=pipeline.provider,
            message=failure_message,
            reason_code="OVERVIEW_FAILED",
            duration_seconds=round(time.perf_counter() - started_at, 1),
        )

    figures_checked, unverified_figures = _check_figures(
        subject, view_texts, facts_by_view
    )
    duration_seconds = round(time.perf_counter() - started_at, 1)
    report("SUCCESS", f"AI Overview written by '{pipeline.model_id}' in {duration_seconds}s.")

    return AiOverview(
        status=OVERVIEW_STATUS_GENERATED,
        model_id=pipeline.model_id,
        provider=pipeline.provider,
        views=view_texts,
        duration_seconds=duration_seconds,
        figures_checked=figures_checked,
        unverified_figures=unverified_figures,
    )
