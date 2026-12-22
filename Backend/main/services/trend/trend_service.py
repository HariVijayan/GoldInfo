"""
Trend analysis orchestration.

    1. retrieve gold and USD/INR history, convert to INR per gram
    2. find the spikes and falls
    3. search the news for each and score the headlines
    4. write the AI Overview, if wanted and a model is available

A failed news search only empties that period; the trends are still returned.
"""

from __future__ import annotations

import logging
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from datetime import datetime
from typing import Any

from main.core.config.settings import Settings, get_settings
from main.core.errors.application_errors import (
    ApplicationError,
    DataProcessingError,
    InputValidationError,
    MarketDataUnavailableError,
    TrendAnalysisError,
)
from main.core.llm.ai_overview_service import generate_ai_overview
from main.services.analysis.analysis_service import SUPPORTED_HISTORY_PERIODS
from main.services.shared.artifact_files import ArtifactFile, build_csv_artifact
from main.services.shared.conversion import convert_gold_history
from main.services.shared.market_data import get_gold_history, get_usd_inr_history
from main.services.shared.retail_pricing import VIEW_ORIGINAL, VIEW_RETAIL
from main.services.shared.run_progress import ProgressHandler, RunProgress
from main.services.trend.headline_relevance import score_headlines
from main.services.trend.trend_detection import TrendPeriod, detect_trend_periods
from main.services.trend.trend_news import NewsFeedError, fetch_news_articles
from main.services.trend.trend_overview import build_trend_overview_facts, build_trend_overview_subject

logger = logging.getLogger("app.trend")

MINIMUM_THRESHOLD_PCT = 0.5
MAXIMUM_THRESHOLD_PCT = 25.0
MAXIMUM_ARTICLES_PER_PERIOD = 5
NEWS_WORKER_COUNT = 4

NEWS_FOUND = "found"
NEWS_NONE_RELEVANT = "none_relevant"
NEWS_UNAVAILABLE = "unavailable"


def _load_price_rows(period: str, progress: RunProgress) -> list[dict[str, Any]]:
    progress.emit("STEP", f"Retrieving gold and USD/INR history (period={period})")
    try:
        gold_history = get_gold_history(period=period)
        usd_inr_history = get_usd_inr_history(period=period)
    except RuntimeError as exc:
        raise MarketDataUnavailableError(f"Market data could not be retrieved. {exc}") from exc
    try:
        converted = convert_gold_history(gold_history, usd_inr_history, requested_period=period)
    except (ValueError, RuntimeError) as exc:
        raise DataProcessingError(f"The prices could not be converted to INR per gram. {exc}") from exc
    rows = converted["gold_inr_per_gram"]
    progress.emit("SUCCESS", f"{len(rows)} INR-per-gram observations ready")
    return rows


def _attach_news(trend: TrendPeriod, settings: Settings) -> dict[str, Any]:
    result: dict[str, Any] = {**asdict(trend), "articles": [], "articles_scanned": 0}
    try:
        articles = fetch_news_articles(
            trend.direction,
            trend.trend_start_date,
            trend.inference_date,
            settings.news_timeout_seconds,
        )
    except NewsFeedError:
        return {**result, "news_status": NEWS_UNAVAILABLE}

    scores = score_headlines([article.title for article in articles], trend.direction)
    relevant = sorted(
        (
            (score, article)
            for score, article in zip(scores, articles)
            if score >= settings.trend_relevance_threshold
        ),
        key=lambda pair: pair[0],
        reverse=True,
    )[:MAXIMUM_ARTICLES_PER_PERIOD]
    result["articles_scanned"] = len(articles)
    result["articles"] = [
        {**asdict(article), "confidence_pct": round(score * 100, 1)} for score, article in relevant
    ]
    result["news_status"] = NEWS_FOUND if relevant else NEWS_NONE_RELEVANT
    return result


def _as_spreadsheet_text(value: str) -> str:
    """Stop a headline from being run as a formula when the CSV is opened."""

    return f"'{value}" if value.startswith(("=", "+", "-", "@")) else value


def _build_artifacts(periods: list[dict[str, Any]]) -> list[ArtifactFile]:
    period_columns = [
        "direction", "trend_start_date", "trend_end_date", "inference_date",
        "trend_sessions", "start_price", "inference_price", "move_pct", "news_status",
    ]
    article_rows = [
        {
            "inference_date": period["inference_date"],
            **article,
            "title": _as_spreadsheet_text(article["title"]),
            "publisher": _as_spreadsheet_text(article["publisher"]),
        }
        for period in periods
        for article in period["articles"]
    ]
    return [
        build_csv_artifact(
            filename="trend_periods.csv",
            description="The spikes and falls found (original INR per gram).",
            column_names=period_columns,
            rows=periods,
        ),
        build_csv_artifact(
            filename="trend_articles.csv",
            description="The headlines that passed the relevance threshold.",
            column_names=["inference_date", "confidence_pct", "published_date", "publisher", "title", "link"],
            rows=article_rows,
        ),
    ]


def _execute(
    period: str,
    threshold_pct: float,
    model_id: str | None,
    ai_overview_enabled: bool,
    progress: RunProgress,
) -> dict[str, Any]:
    settings = get_settings()
    progress.emit("START", f"Trend analysis started (period={period}, threshold {threshold_pct:g}%)")
    rows = _load_price_rows(period, progress)

    found = detect_trend_periods(
        rows, threshold_pct, settings.trend_rolling_window, settings.trend_reversal_ratio
    )
    # Keep the largest moves so the news searches stay few, then show newest first.
    kept = sorted(found, key=lambda item: abs(item.move_pct), reverse=True)[: settings.trend_max_periods]
    kept.sort(key=lambda item: item.inference_date, reverse=True)
    progress.emit("SUCCESS", f"Found {len(found)} spike(s) and fall(s); using {len(kept)}")

    periods: list[dict[str, Any]] = []
    if kept:
        progress.emit("STEP", f"Searching the news and scoring headlines for {len(kept)} trend period(s)")
        with ThreadPoolExecutor(max_workers=NEWS_WORKER_COUNT) as executor:
            periods = list(executor.map(lambda item: _attach_news(item, settings), kept))
        failed = sum(1 for item in periods if item["news_status"] == NEWS_UNAVAILABLE)
        if failed:
            progress.emit("WARNING", f"News could not be retrieved for {failed} trend period(s)")

    for artifact in _build_artifacts(periods):
        progress.keep(artifact)

    if periods:
        facts = build_trend_overview_facts(periods, period, threshold_pct)
        overview = generate_ai_overview(
            build_trend_overview_subject(facts),
            {VIEW_ORIGINAL: facts},
            model_id,
            report_progress=progress.emit,
            enabled=ai_overview_enabled,
        ).to_dict()
    else:
        overview = {
            "status": "skipped", "model": None, "provider": None, "views": {},
            "message": "No spike or fall to summarize.", "reason_code": None,
            "duration_seconds": None,
            "grounding": {"figures_checked": 0, "unverified_figures": []},
        }
    if VIEW_ORIGINAL in overview["views"]:
        overview["views"][VIEW_RETAIL] = overview["views"][VIEW_ORIGINAL]

    progress.emit("INFO", "Trend analysis completed.")
    return {
        "run_id": progress.run_id,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "request": {
            "period": period,
            "threshold_pct": threshold_pct,
            "requested_model": model_id,
            "ai_overview_enabled": ai_overview_enabled,
            "rolling_window": settings.trend_rolling_window,
            "relevance_threshold_pct": round(settings.trend_relevance_threshold * 100, 1),
        },
        "data_start": str(rows[0]["date"])[:10],
        "data_end": str(rows[-1]["date"])[:10],
        "periods_found": len(found),
        "periods": periods,
        "ai_overview": overview,
        "metadata": progress.metadata(),
    }


def run_trend_analysis(
    period: str,
    threshold_pct: float | None = None,
    model_id: str | None = None,
    progress_handler: ProgressHandler | None = None,
    ai_overview_enabled: bool = True,
) -> dict[str, Any]:
    if period not in SUPPORTED_HISTORY_PERIODS:
        raise InputValidationError(
            f"period must be one of {', '.join(SUPPORTED_HISTORY_PERIODS)}.", field="period"
        )
    if threshold_pct is None:
        threshold_pct = get_settings().trend_default_threshold_pct
    if not MINIMUM_THRESHOLD_PCT <= threshold_pct <= MAXIMUM_THRESHOLD_PCT:
        raise InputValidationError(
            f"threshold_pct must be between {MINIMUM_THRESHOLD_PCT:g} and {MAXIMUM_THRESHOLD_PCT:g}.",
            field="threshold_pct",
        )

    progress = RunProgress(uuid.uuid4().hex, progress_handler)
    try:
        return _execute(period, threshold_pct, model_id, ai_overview_enabled, progress)
    except ApplicationError as exc:
        exc.run_metadata = progress.metadata()
        raise
    except Exception as exc:
        logger.exception("run=%s unexpected trend analysis failure", progress.run_id)
        error = TrendAnalysisError(
            "The trend analysis could not be completed because of an internal "
            "error. Details were written to the server log.",
            http_status_code=500,
        )
        error.run_metadata = progress.metadata()
        raise error from exc
