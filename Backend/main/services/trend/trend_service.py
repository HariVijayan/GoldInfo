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
from dataclasses import asdict, dataclass
from datetime import date, datetime
from typing import Any

from main.core.config.settings import MAXIMUM_TREND_LIMIT, Settings, get_settings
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
from main.services.shared.market_data_store import get_market_snapshot
from main.services.shared.retail_pricing import VIEW_ORIGINAL, VIEW_RETAIL
from main.services.shared.run_progress import ProgressHandler, RunProgress
from main.services.trend.headline_relevance import score_headlines
from main.services.trend.trend_detection import (
    DIRECTION_FALL,
    DIRECTION_SPIKE,
    TrendPeriod,
    detect_trend_periods,
)
from main.services.trend.trend_news import NewsFeedError, fetch_news_articles
from main.services.trend.trend_overview import build_trend_overview_facts, build_trend_overview_subject

logger = logging.getLogger("app.trend")

MINIMUM_THRESHOLD_PCT = 0.5
MAXIMUM_THRESHOLD_PCT = 50.0
SELECTION_LARGEST = "largest"
SELECTION_LATEST = "latest"
SELECTION_EARLIEST = "earliest"
SUPPORTED_SELECTIONS = (SELECTION_LARGEST, SELECTION_LATEST, SELECTION_EARLIEST)
MAXIMUM_ARTICLES_PER_PERIOD = 5
NEWS_WORKER_COUNT = 4

NEWS_FOUND = "found"
NEWS_NONE_RELEVANT = "none_relevant"
NEWS_UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class TrendOptions:
    """What the user asked for, with every default already filled in."""

    # None when a date range was chosen instead.
    period: str | None
    start_date: date | None
    end_date: date | None
    spike_threshold_pct: float
    fall_threshold_pct: float
    selection: str
    limit: int

    def range_description(self) -> str:
        """The chosen period or dates, for messages."""
        if self.period is not None:
            return f"period={self.period}"
        return f"{self.start_date or 'oldest'} to {self.end_date or 'latest'}"


def _load_price_rows(options: TrendOptions, progress: RunProgress) -> list[dict[str, Any]]:
    """INR per gram prices inside the chosen range."""
    history_period = options.period or "max"
    progress.emit("STEP", f"Retrieving gold and USD/INR history ({options.range_description()})")
    try:
        snapshot = get_market_snapshot(history_period)
    except RuntimeError as exc:
        raise MarketDataUnavailableError(f"Market data could not be retrieved. {exc}") from exc
    try:
        converted = convert_gold_history(
            snapshot.gold_history, snapshot.usd_inr_history, requested_period=history_period
        )
    except (ValueError, RuntimeError) as exc:
        raise DataProcessingError(f"The prices could not be converted to INR per gram. {exc}") from exc

    # Only days inside the chosen range are used, also to confirm a turn.
    first = options.start_date.isoformat() if options.start_date else ""
    last = options.end_date.isoformat() if options.end_date else "9999-12-31"
    rows = [row for row in converted["gold_inr_per_gram"] if first <= str(row["date"])[:10] <= last]
    if not rows:
        raise InputValidationError("There are no prices between those dates.", field="start_date")
    progress.emit("SUCCESS", f"{len(rows)} INR-per-gram observations ready")
    return rows


def _select_periods(periods: list[TrendPeriod], selection: str, limit: int) -> list[TrendPeriod]:
    """The wanted periods, newest first. The input is oldest first."""

    if selection == SELECTION_EARLIEST:
        chosen = periods[:limit]
    elif selection == SELECTION_LATEST:
        chosen = periods[-limit:]
    else:
        chosen = sorted(periods, key=lambda item: abs(item.move_pct), reverse=True)[:limit]
    return sorted(chosen, key=lambda item: item.inference_date, reverse=True)


def _attach_news(trend: TrendPeriod, settings: Settings) -> dict[str, Any]:
    """Add the relevant headlines to one trend period."""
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
    # Shown from the start of the trend to its end; confidence settles a shared date.
    relevant.sort(key=lambda pair: (pair[1].published_date, -pair[0]))
    result["articles_scanned"] = len(articles)
    result["articles"] = [
        {**asdict(article), "confidence_pct": round(score * 100, 1)} for score, article in relevant
    ]
    result["news_status"] = NEWS_FOUND if relevant else NEWS_NONE_RELEVANT
    return result


def _as_spreadsheet_text(value: str) -> str:
    """Stop a headline from being run as a formula when the CSV is opened."""

    return f"'{value}" if value.startswith(("=", "+", "-", "@")) else value


def _build_artifacts(direction: str, periods: list[dict[str, Any]]) -> list[ArtifactFile]:
    """The periods and headlines of one direction, as two CSV files."""

    period_columns = [
        "trend_start_date", "trend_end_date", "inference_date", "trend_sessions",
        "start_price", "inference_price", "move_pct", "news_status",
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
            filename=f"trend_{direction}s.csv",
            description=f"The {direction}s shown (original INR per gram).",
            column_names=period_columns,
            rows=periods,
        ),
        build_csv_artifact(
            filename=f"trend_{direction}_articles.csv",
            description=f"The headlines for each {direction}.",
            column_names=["inference_date", "confidence_pct", "published_date", "publisher", "title", "link"],
            rows=article_rows,
        ),
    ]


def _execute(
    options: TrendOptions,
    model_id: str | None,
    ai_overview_enabled: bool,
    progress: RunProgress,
) -> dict[str, Any]:
    """Detect trends, gather news and build the response."""
    settings = get_settings()
    progress.emit(
        "START",
        f"Trend analysis started ({options.range_description()}, spike {options.spike_threshold_pct:g}%, "
        f"fall {options.fall_threshold_pct:g}%)",
    )
    rows = _load_price_rows(options, progress)

    # Each direction is detected with its own threshold, so one never shifts the other.
    found: dict[str, list[TrendPeriod]] = {}
    for direction, threshold_pct in (
        (DIRECTION_SPIKE, options.spike_threshold_pct),
        (DIRECTION_FALL, options.fall_threshold_pct),
    ):
        detected = detect_trend_periods(
            rows, threshold_pct, settings.trend_rolling_window, settings.trend_reversal_ratio
        )
        found[direction] = [item for item in detected if item.direction == direction]

    kept = [
        item
        for periods in found.values()
        for item in _select_periods(periods, options.selection, options.limit)
    ]
    progress.emit(
        "SUCCESS",
        f"Found {len(found[DIRECTION_SPIKE])} spike(s) and {len(found[DIRECTION_FALL])} fall(s); "
        f"using {len(kept)}",
    )

    periods_with_news: list[dict[str, Any]] = []
    if kept:
        progress.emit("STEP", f"Searching the news and scoring headlines for {len(kept)} trend period(s)")
        with ThreadPoolExecutor(max_workers=NEWS_WORKER_COUNT) as executor:
            periods_with_news = list(executor.map(lambda item: _attach_news(item, settings), kept))
        failed = sum(1 for item in periods_with_news if item["news_status"] == NEWS_UNAVAILABLE)
        if failed:
            progress.emit("WARNING", f"News could not be retrieved for {failed} trend period(s)")

    spikes = [item for item in periods_with_news if item["direction"] == DIRECTION_SPIKE]
    falls = [item for item in periods_with_news if item["direction"] == DIRECTION_FALL]
    for artifact in _build_artifacts(DIRECTION_SPIKE, spikes) + _build_artifacts(DIRECTION_FALL, falls):
        progress.keep(artifact)

    data_start, data_end = str(rows[0]["date"])[:10], str(rows[-1]["date"])[:10]
    if periods_with_news:
        facts = build_trend_overview_facts(
            spikes, falls, options.period, data_start, data_end,
            options.spike_threshold_pct, options.fall_threshold_pct,
        )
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
            "period": options.period,
            "start_date": options.start_date.isoformat() if options.start_date else None,
            "end_date": options.end_date.isoformat() if options.end_date else None,
            "spike_threshold_pct": options.spike_threshold_pct,
            "fall_threshold_pct": options.fall_threshold_pct,
            "selection": options.selection,
            "limit": options.limit,
            "requested_model": model_id,
            "ai_overview_enabled": ai_overview_enabled,
            "rolling_window": settings.trend_rolling_window,
            "relevance_threshold_pct": round(settings.trend_relevance_threshold * 100, 1),
        },
        "data_start": data_start,
        "data_end": data_end,
        "spikes_found": len(found[DIRECTION_SPIKE]),
        "falls_found": len(found[DIRECTION_FALL]),
        "spikes": spikes,
        "falls": falls,
        "ai_overview": overview,
        "metadata": progress.metadata(),
    }


def run_trend_analysis(
    period: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    spike_threshold_pct: float | None = None,
    fall_threshold_pct: float | None = None,
    selection: str = SELECTION_LARGEST,
    limit: int | None = None,
    model_id: str | None = None,
    progress_handler: ProgressHandler | None = None,
    ai_overview_enabled: bool = True,
) -> dict[str, Any]:
    """Validate the inputs and run one trend analysis."""
    settings = get_settings()
    has_dates = start_date is not None or end_date is not None
    if (period is None) != has_dates:
        raise InputValidationError("Choose either a period or a date range.", field="period")
    if period is not None and period not in SUPPORTED_HISTORY_PERIODS:
        raise InputValidationError(
            f"period must be one of {', '.join(SUPPORTED_HISTORY_PERIODS)}.", field="period"
        )
    if start_date and end_date and start_date >= end_date:
        raise InputValidationError("The start date must be before the end date.", field="start_date")

    options = TrendOptions(
        period=period,
        start_date=start_date,
        end_date=end_date,
        spike_threshold_pct=(
            settings.trend_default_spike_pct if spike_threshold_pct is None else spike_threshold_pct
        ),
        fall_threshold_pct=(
            settings.trend_default_fall_pct if fall_threshold_pct is None else fall_threshold_pct
        ),
        selection=selection,
        limit=settings.trend_default_limit if limit is None else limit,
    )
    for name in ("spike_threshold_pct", "fall_threshold_pct"):
        if not MINIMUM_THRESHOLD_PCT <= getattr(options, name) <= MAXIMUM_THRESHOLD_PCT:
            raise InputValidationError(
                f"{name} must be between {MINIMUM_THRESHOLD_PCT:g} and {MAXIMUM_THRESHOLD_PCT:g}.", field=name
            )
    if options.selection not in SUPPORTED_SELECTIONS:
        raise InputValidationError(
            f"selection must be one of {', '.join(SUPPORTED_SELECTIONS)}.", field="selection"
        )
    if not 1 <= options.limit <= MAXIMUM_TREND_LIMIT:
        raise InputValidationError(f"limit must be from 1 to {MAXIMUM_TREND_LIMIT}.", field="limit")

    progress = RunProgress(uuid.uuid4().hex, progress_handler)
    try:
        return _execute(options, model_id, ai_overview_enabled, progress)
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
