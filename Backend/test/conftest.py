"""
Shared fixtures.

* Every test runs with its own log folder and fresh settings and caches.
* No test touches the network: market data is synthetic and the language
  model is a scripted fake.
"""

from __future__ import annotations

import os
import tempfile

# main.app builds the application when it is imported, which opens the log
# files. Point them at a throwaway folder before any test module imports it,
# so running the tests never writes into the project's own logs folder.
os.environ.setdefault("APP_LOG_DIRECTORY", tempfile.mkdtemp(prefix="app_test_logs_"))
# The tests must never read the project's real Backend/.env.
os.environ["APP_ENV_FILE"] = os.path.join(tempfile.gettempdir(), "app_no_such_env_file")
# Saved market data goes to a throwaway folder too, and starting the
# application must not fetch anything by itself.
os.environ["APP_ARTIFACTS_DIRECTORY"] = tempfile.mkdtemp(prefix="app_test_artifacts_")
os.environ["APP_MARKET_WARMUP_ENABLED"] = "false"

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from main.core.config import settings as settings_module
from main.core.llm.model_pipelines import AvailableModel, ModelPipeline
from main.core.logging.system_logging import shutdown_system_logging
from main.services.shared.market_history_cache import clear_market_history_cache

SYNTHETIC_START = "2004-01-01"
SYNTHETIC_END = "2026-11-20"
PERIOD_DAYS = {
    "5d": 7, "1mo": 31, "3mo": 92, "6mo": 183, "1y": 366,
    "2y": 731, "5y": 1827, "10y": 3653, "ytd": 325,
}

DEFAULT_OVERVIEW_REPLY = (
    "[ORIGINAL]\nGold is worth 100 rupees.\n[RETAIL]\nRetail gold is worth 115 rupees."
)


def build_synthetic_close_prices(ticker: str, period: str) -> pd.DataFrame:
    """A reproducible random-walk price history that looks like yfinance output."""

    is_gold = ticker == "GC=F"
    random_generator = np.random.default_rng(7 if is_gold else 11)
    all_dates = pd.bdate_range(SYNTHETIC_START, SYNTHETIC_END)
    daily_steps = random_generator.normal(
        0.0003 if is_gold else 0.0001, 0.01 if is_gold else 0.002, len(all_dates)
    )
    prices = pd.Series(
        (400 if is_gold else 44) * np.exp(np.cumsum(daily_steps)), index=all_dates
    )
    if period != "max":
        prices = prices[prices.index >= all_dates[-1] - pd.Timedelta(days=PERIOD_DAYS[period])]
    return pd.DataFrame({"Close": prices})


class ScriptedPipeline(ModelPipeline):
    """A language model that answers with a fixed text, or fails on demand."""

    def __init__(self, reply: str = DEFAULT_OVERVIEW_REPLY, error: Exception | None = None):
        super().__init__(AvailableModel("fake:1b", "fake", "fake:1b"))
        self.reply = reply
        self.error = error
        self.received_messages: list[list[dict]] = []

    def generate_text(self, messages):
        self.received_messages.append(messages)
        if self.error is not None:
            raise self.error
        return self.reply


@pytest.fixture(autouse=True)
def isolated_runtime(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_LOG_DIRECTORY", str(tmp_path / "logs"))
    monkeypatch.setenv("APP_ENV_FILE", str(tmp_path / "no_such_env_file"))
    monkeypatch.setenv("APP_ARTIFACTS_DIRECTORY", str(tmp_path / "artifacts"))
    for variable_name in (
        "APP_DEFAULT_MODEL", "APP_MODEL_TIMEOUT_SECONDS", "APP_LOG_LEVEL",
        "APP_MODEL_CONTEXT_TOKENS", "APP_MODEL_MAX_OUTPUT_TOKENS",
        "APP_MODEL_TEMPERATURE", "APP_MODEL_KEEP_ALIVE",
        "APP_LOG_MAX_BYTES", "APP_LOG_BACKUP_COUNT", "APP_PROJECT_NAME",
        "APP_BUYING_SIGNAL_BEST_PCT", "APP_BUYING_SIGNAL_GOOD_PCT",
        "APP_BUYING_SIGNAL_BAD_PCT", "APP_BUYING_SIGNAL_TERRIBLE_PCT",
        "APP_CORS_ORIGINS", "APP_AI_OVERVIEW_ENABLED", "APP_API_DOCS_ENABLED",
        "APP_RATE_LIMIT_RUNS_PER_MINUTE", "APP_RATE_LIMIT_LOOKUPS_PER_MINUTE",
        "APP_MAX_CONCURRENT_RUNS", "APP_TRUSTED_PROXY_IPS",
        "APP_MARKET_ARTIFACT_MAX_AGE_SECONDS", "APP_ARTIFACT_CLEANUP_INTERVAL_SECONDS",
        "APP_TREND_DEFAULT_SPIKE_PCT", "APP_TREND_DEFAULT_FALL_PCT", "APP_TREND_ROLLING_WINDOW", "APP_TREND_REVERSAL_RATIO",
        "APP_TREND_RELEVANCE_THRESHOLD", "APP_TREND_DEFAULT_LIMIT", "APP_NEWS_TIMEOUT_SECONDS",
    ):
        monkeypatch.delenv(variable_name, raising=False)
    settings_module.reset_settings_cache()
    clear_market_history_cache()
    yield
    shutdown_system_logging()
    settings_module.reset_settings_cache()
    clear_market_history_cache()


@pytest.fixture
def synthetic_market(monkeypatch):
    """Replace the yfinance download with synthetic prices. Returns the call log."""

    download_calls: list[dict] = []

    def fake_download(ticker, period="max", interval="1d", auto_adjust=False, progress=False):
        download_calls.append({"ticker": ticker, "period": period})
        return build_synthetic_close_prices(ticker, period)

    monkeypatch.setattr("main.services.shared.market_data.yf.download", fake_download)
    return download_calls


@pytest.fixture
def install_pipeline(monkeypatch):
    """Make the model check succeed with a scripted pipeline, or fail with an error."""

    def install(reply: str = DEFAULT_OVERVIEW_REPLY, error: Exception | None = None,
                unavailable_error: Exception | None = None) -> ScriptedPipeline:
        pipeline = ScriptedPipeline(reply, error)

        def fake_resolve(model_id):
            if unavailable_error is not None:
                raise unavailable_error
            return pipeline

        monkeypatch.setattr("main.core.llm.llm_gateway.resolve_pipeline", fake_resolve)
        return pipeline

    return install


@pytest.fixture
def api_client(synthetic_market, install_pipeline):
    """A test client for the full application with a working fake model."""

    from main.app import create_app

    install_pipeline()
    with TestClient(create_app(), raise_server_exceptions=False) as client:
        yield client


# ---------------------------------------------------------------------------
# Whole-feature results, computed once per test session.
#
# The forecast alone takes several seconds, and the artifact, overview and
# service tests all need a real result to inspect.
# ---------------------------------------------------------------------------


def _run_with_synthetic_environment(tmp_path_factory, run):
    with pytest.MonkeyPatch.context() as session_patch:
        session_patch.setenv("APP_LOG_DIRECTORY", str(tmp_path_factory.mktemp("session_logs")))
        session_patch.setenv("APP_ARTIFACTS_DIRECTORY", str(tmp_path_factory.mktemp("session_artifacts")))
        settings_module.reset_settings_cache()
        clear_market_history_cache()

        def fake_download(ticker, period="max", interval="1d", auto_adjust=False, progress=False):
            return build_synthetic_close_prices(ticker, period)

        session_patch.setattr("main.services.shared.market_data.yf.download", fake_download)
        scripted_pipeline = ScriptedPipeline()
        session_patch.setattr(
            "main.core.llm.llm_gateway.resolve_pipeline", lambda model_id: scripted_pipeline
        )
        try:
            return run()
        finally:
            settings_module.reset_settings_cache()
            clear_market_history_cache()


@pytest.fixture(scope="session")
def forecast_run_result(tmp_path_factory):
    from main.services.forecast.forecast_service import run_forecast

    return _run_with_synthetic_environment(
        tmp_path_factory, lambda: run_forecast(horizon_weeks=26, frequency="weekly")
    )


@pytest.fixture(scope="session")
def savings_run_result(tmp_path_factory):
    from datetime import date

    from main.services.savings.savings_service import run_savings_comparison

    return _run_with_synthetic_environment(
        tmp_path_factory, lambda: run_savings_comparison(start_date=date(2015, 1, 1))
    )


@pytest.fixture(scope="session")
def monthly_run_result(tmp_path_factory):
    from datetime import date

    from main.services.savings_monthly.monthly_service import run_monthly_savings_comparison

    return _run_with_synthetic_environment(
        tmp_path_factory, lambda: run_monthly_savings_comparison(start_date=date(2015, 1, 1))
    )


@pytest.fixture(scope="session")
def analysis_run_result(tmp_path_factory):
    from main.services.analysis.analysis_service import run_analysis

    return _run_with_synthetic_environment(tmp_path_factory, lambda: run_analysis("1y"))
