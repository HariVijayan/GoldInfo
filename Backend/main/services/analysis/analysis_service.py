"""
Historical analysis orchestration.

Order of work (the AI model never decides or performs any step):

    1. retrieve gold and USD/INR history
    2. align the dates and convert to INR per gram
    3. calculate the statistics, for the original and the retail view
    4. check whether an AI model is available
    5. if it is, write the AI Overview from the final statistics

Steps 1 to 3 always run first. A missing or failing model only removes the
overview; the statistics are returned either way.
"""

from __future__ import annotations

import logging
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from main.core.errors.application_errors import (
    AnalysisError,
    ApplicationError,
    DataProcessingError,
    InputValidationError,
    MarketDataUnavailableError,
)
from main.core.llm.ai_overview_service import generate_ai_overview
from main.services.analysis.analysis_artifacts import (
    build_analysis_report_artifact,
    build_gold_inr_per_gram_retail_artifact,
    build_gold_inr_per_ounce_retail_artifact,
)
from main.services.analysis.analysis_buying_signal import build_buying_signal
from main.services.analysis.analysis_events import (
    ProgressHandler,
    create_progress_event,
)
from main.services.analysis.analysis_overview import (
    build_analysis_overview_facts,
    build_analysis_overview_subject,
)
from main.services.analysis.analysis_statistics import analyze_gold_history
from main.services.shared.artifact_files import ArtifactFile, build_run_metadata
from main.services.shared.conversion import convert_gold_history
from main.services.shared.market_data import get_gold_history, get_usd_inr_history
from main.services.shared.market_dataset_artifacts import (
    build_gold_inr_per_gram_artifact,
    build_gold_inr_per_ounce_artifact,
    build_gold_usd_per_gram_artifact,
    build_gold_usd_per_ounce_artifact,
    build_usd_inr_artifact,
)
from main.services.shared.retail_pricing import (
    DEFAULT_RETAIL_CHARGE_PCT,
    build_retail_gold_datasets,
    retail_multiplier,
    validate_retail_charge_pct,
)

logger = logging.getLogger("goldinfo.analysis")

# The periods the market data provider understands.
SUPPORTED_HISTORY_PERIODS = (
    "5d",
    "1mo",
    "3mo",
    "6mo",
    "1y",
    "2y",
    "5y",
    "10y",
    "ytd",
    "max",
)

GOLD_TICKER = "GC=F"
FX_TICKER = "INR=X"
DATA_INTERVAL = "1d"
TARGET_CURRENCY = "INR"
TARGET_UNIT = "gram"


@dataclass
class _AnalysisRun:
    """Everything one run needs while it works."""

    period: str
    retail_charge_pct: float
    requested_model_id: str | None
    ai_overview_enabled: bool
    progress_handler: ProgressHandler | None
    run_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())
    artifact_files: dict[str, ArtifactFile] = field(default_factory=dict)

    def emit(self, event_type: str, message: str, artifact: ArtifactFile | None = None) -> None:
        logger.info("run=%s %s %s", self.run_id, event_type, message)
        if self.progress_handler is None:
            return
        try:
            self.progress_handler(
                create_progress_event(
                    event_type, message, dict(artifact) if artifact else None
                )
            )
        except Exception:  # noqa: BLE001 - a listener must not break the run
            logger.exception("run=%s progress listener failed", self.run_id)

    def keep(self, artifact: ArtifactFile, message: str | None = None) -> None:
        self.artifact_files[artifact["filename"]] = artifact
        row_count = artifact["row_count"]
        default_message = (
            f"Prepared {artifact['filename']} ({row_count} rows)"
            if row_count is not None
            else f"Prepared {artifact['filename']}"
        )
        self.emit("ARTIFACT", message or default_message, artifact)

    def request_parameters(self) -> dict[str, Any]:
        return {
            "period": self.period,
            "retail_charge_pct": self.retail_charge_pct,
            "requested_model": self.requested_model_id,
            "ai_overview_enabled": self.ai_overview_enabled,
            "gold_ticker": GOLD_TICKER,
            "fx_ticker": FX_TICKER,
            "interval": DATA_INTERVAL,
            "target_currency": TARGET_CURRENCY,
            "target_unit": TARGET_UNIT,
        }


def _require_observations(history: Any, description: str) -> list:
    observations = history.get("observations") if isinstance(history, dict) else None
    if not isinstance(observations, list) or not observations:
        raise DataProcessingError(f"{description} returned no usable observations.")
    return observations


def _retrieve_market_data(run: _AnalysisRun) -> tuple[dict, dict]:
    run.emit("STEP", f"Retrieving gold futures history (period={run.period})")
    try:
        gold_history = get_gold_history(
            period=run.period, ticker=GOLD_TICKER, interval=DATA_INTERVAL
        )
    except RuntimeError as exc:
        raise MarketDataUnavailableError(
            f"Gold market data could not be retrieved. {exc}"
        ) from exc
    gold_observations = _require_observations(gold_history, "Gold history")
    run.emit(
        "SUCCESS",
        f"Gold history retrieved: {len(gold_observations)} observations, "
        f"latest date={gold_history.get('latest_observation_date')}",
    )
    run.keep(build_gold_usd_per_ounce_artifact(gold_history))
    run.keep(build_gold_usd_per_gram_artifact(gold_history))

    run.emit("STEP", f"Retrieving USD/INR exchange-rate history (period={run.period})")
    try:
        usd_inr_history = get_usd_inr_history(
            period=run.period, ticker=FX_TICKER, interval=DATA_INTERVAL
        )
    except RuntimeError as exc:
        raise MarketDataUnavailableError(
            f"USD/INR exchange-rate data could not be retrieved. {exc}"
        ) from exc
    fx_observations = _require_observations(usd_inr_history, "USD/INR history")
    run.emit(
        "SUCCESS",
        f"USD/INR history retrieved: {len(fx_observations)} observations, "
        f"latest date={usd_inr_history.get('latest_observation_date')}",
    )
    run.keep(build_usd_inr_artifact(usd_inr_history))
    return gold_history, usd_inr_history


def _analyze_both_price_views(
    original_gram_rows: list[dict[str, Any]],
    retail_gram_rows: list[dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Run the two independent analyses side by side."""

    with ThreadPoolExecutor(max_workers=2) as executor:
        original_future = executor.submit(analyze_gold_history, original_gram_rows)
        retail_future = executor.submit(analyze_gold_history, retail_gram_rows)
        return original_future.result(), retail_future.result()


def _process_market_data(run: _AnalysisRun) -> dict[str, Any]:
    """Steps 1 to 3. Returns every processed result."""

    gold_history, usd_inr_history = _retrieve_market_data(run)

    run.emit("STEP", "Converting and aligning gold and USD/INR data")
    try:
        converted_data = convert_gold_history(
            gold_history, usd_inr_history, requested_period=run.period
        )
    except (ValueError, RuntimeError) as exc:
        raise DataProcessingError(
            f"Gold and USD/INR data could not be converted to INR per gram. {exc}"
        ) from exc

    inr_per_gram = converted_data["gold_inr_per_gram"]
    run.emit(
        "SUCCESS",
        "Gold and USD/INR data aligned successfully: "
        f"{len(inr_per_gram)} INR-per-gram observations",
    )
    run.keep(build_gold_inr_per_ounce_artifact(converted_data))
    run.keep(build_gold_inr_per_gram_artifact(converted_data))

    run.emit("STEP", "Calculating descriptive statistics from INR-per-gram data")
    try:
        retail_data = build_retail_gold_datasets(converted_data, run.retail_charge_pct)
        analysis, retail_analysis = _analyze_both_price_views(
            inr_per_gram, retail_data["gold_inr_per_gram"]
        )
    except (ValueError, KeyError) as exc:
        raise DataProcessingError(
            f"The INR-per-gram statistics could not be calculated. {exc}"
        ) from exc

    run.emit("STEP", "Comparing today's price with the average of earlier periods")
    try:
        buying_signal = build_buying_signal(inr_per_gram, run.period)
        retail_buying_signal = build_buying_signal(
            retail_data["gold_inr_per_gram"], run.period
        )
    except (ValueError, KeyError) as exc:
        raise DataProcessingError(
            f"The buying signal could not be calculated. {exc}"
        ) from exc
    headline = buying_signal["headline"]
    run.emit(
        "SUCCESS",
        f"Buying signal calculated for {len(buying_signal['windows'])} period(s)"
        + (f"; over the previous {headline['label']} it is {headline['rating']}" if headline else ""),
    )

    run.keep(
        build_gold_inr_per_ounce_retail_artifact(retail_data, run.retail_charge_pct)
    )
    run.keep(
        build_gold_inr_per_gram_retail_artifact(retail_data, run.retail_charge_pct)
    )
    run.emit(
        "SUCCESS",
        "Historical INR-per-gram statistics calculated for the original and "
        f"the retail (+{run.retail_charge_pct:g}%) views",
    )

    return {
        "converted_data": converted_data,
        "retail_data": retail_data,
        "analysis": analysis,
        "retail_analysis": retail_analysis,
        "buying_signal": buying_signal,
        "retail_buying_signal": retail_buying_signal,
    }


def _keep_report(run: _AnalysisRun, processed: dict[str, Any], ai_overview: dict | None) -> None:
    converted_data = processed["converted_data"]
    run.keep(
        build_analysis_report_artifact(
            run_id=run.run_id,
            run_started_at=run.started_at,
            request_parameters=run.request_parameters(),
            analysis=processed["analysis"],
            dataset_metadata=converted_data.get("metadata"),
            retail_charge_pct=run.retail_charge_pct,
            retail_analysis=processed["retail_analysis"],
            retail_dataset_metadata=processed["retail_data"].get("metadata"),
            ai_overview=ai_overview,
            buying_signal=processed["buying_signal"],
        ),
        message=(
            "Prepared analysis.txt (statistics)"
            if ai_overview is None
            else "Updated analysis.txt with the AI Overview result"
        ),
    )


def _execute_analysis(run: _AnalysisRun) -> dict[str, Any]:
    run.emit(
        "START",
        f"GoldInfo analysis started (period={run.period}, "
        f"retail charge +{run.retail_charge_pct:g}%)",
    )

    processed = _process_market_data(run)
    _keep_report(run, processed, ai_overview=None)

    overview_facts = build_analysis_overview_facts(
        processed["analysis"],
        processed["retail_analysis"],
        run.period,
        processed["buying_signal"],
        processed["retail_buying_signal"],
    )
    overview = generate_ai_overview(
        build_analysis_overview_subject(overview_facts, run.retail_charge_pct),
        overview_facts,
        run.requested_model_id,
        report_progress=run.emit,
        enabled=run.ai_overview_enabled,
    )
    ai_overview = overview.to_dict()
    # The report always records the outcome: the overview text, or why
    # there is none.
    _keep_report(run, processed, ai_overview)

    run.emit("INFO", "Analysis completed.")

    return {
        "run_id": run.run_id,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "request": run.request_parameters(),
        "analysis": processed["analysis"],
        "buying_signal": processed["buying_signal"],
        "processed_data": processed["converted_data"],
        "retail": {
            "retail_charge_pct": run.retail_charge_pct,
            "multiplier": retail_multiplier(run.retail_charge_pct),
            "analysis": processed["retail_analysis"],
            "buying_signal": processed["retail_buying_signal"],
            "processed_data": processed["retail_data"],
        },
        "ai_overview": ai_overview,
        "metadata": build_run_metadata(run.artifact_files),
    }


def run_analysis(
    period: str,
    retail_charge_pct: float = DEFAULT_RETAIL_CHARGE_PCT,
    model_id: str | None = None,
    progress_handler: ProgressHandler | None = None,
    ai_overview_enabled: bool = True,
) -> dict[str, Any]:
    if period not in SUPPORTED_HISTORY_PERIODS:
        raise InputValidationError(
            f"period must be one of {', '.join(SUPPORTED_HISTORY_PERIODS)}.",
            field="period",
        )
    try:
        retail_charge_pct = validate_retail_charge_pct(retail_charge_pct)
    except ValueError as exc:
        raise InputValidationError(str(exc), field="retail_charge_pct") from exc

    run = _AnalysisRun(
        period=period,
        retail_charge_pct=retail_charge_pct,
        requested_model_id=model_id,
        ai_overview_enabled=ai_overview_enabled,
        progress_handler=progress_handler,
    )
    logger.info(
        "run=%s analysis requested period=%s retail_charge=%s model=%s "
        "ai_overview=%s",
        run.run_id,
        period,
        retail_charge_pct,
        model_id or "default",
        "on" if ai_overview_enabled else "off",
    )

    try:
        return _execute_analysis(run)
    except ApplicationError as exc:
        exc.run_metadata = build_run_metadata(run.artifact_files)
        raise
    except Exception as exc:
        logger.exception("run=%s unexpected analysis failure", run.run_id)
        error = AnalysisError(
            "The analysis could not be completed because of an internal "
            "error. Details were written to the server log.",
            http_status_code=500,
        )
        error.run_metadata = build_run_metadata(run.artifact_files)
        raise error from exc
