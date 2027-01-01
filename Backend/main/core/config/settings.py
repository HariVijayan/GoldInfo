"""
Central application settings.

Every tunable value is read here, once, so the rest of the code never calls
os.environ directly. Values come from real environment variables, else from
the Backend/.env file, else from the defaults below. A missing or malformed
value falls back to its default and is reported in the system log; a bad
setting must never stop the server from starting.

The variables are documented, with their meaning and defaults, in
Backend/.env itself. APP_ENV_FILE points to a different env file.

The .env file
-------------
One NAME=value per line. Blank lines and lines starting with # are ignored.
Values may be wrapped in single or double quotes, and an unquoted value may
end with a comment ( # like this). Precedence, highest first: real
environment variables (set in the shell or by the host), the .env file, the
defaults in this module. A missing or unreadable .env file is not an error.
"""

from __future__ import annotations

import logging
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import MutableMapping

logger = logging.getLogger("app.settings")

DEFAULT_PROJECT_NAME = "Gold Trends"
APPLICATION_DESCRIPTION = "Local gold price analysis API"
APPLICATION_VERSION = "1.0.0"

BACKEND_ROOT_DIRECTORY = Path(__file__).resolve().parents[3]

SYSTEM_LOG_FILE_NAME = "systemlog.txt"

VALID_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

DEFAULT_ALLOWED_CORS_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
)
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_LOG_FILE_MAXIMUM_BYTES = 5 * 1024 * 1024
DEFAULT_LOG_FILE_BACKUP_COUNT = 5
DEFAULT_RATE_LIMIT_RUNS_PER_MINUTE = 30
DEFAULT_RATE_LIMIT_LOOKUPS_PER_MINUTE = 120
DEFAULT_MAXIMUM_CONCURRENT_RUNS = 4
DEFAULT_MODEL_TIMEOUT_SECONDS = 300.0
DEFAULT_MODEL_CONTEXT_TOKENS = 8192
DEFAULT_MODEL_MAX_OUTPUT_TOKENS = 800
DEFAULT_MODEL_TEMPERATURE = 0.2
DEFAULT_MODEL_KEEP_ALIVE = "30m"
DEFAULT_MARKET_ARTIFACT_MAX_AGE_SECONDS = 24 * 60 * 60
DEFAULT_ARTIFACT_CLEANUP_INTERVAL_SECONDS = 24 * 60 * 60
# The longest wait Python's thread timers accept is far above this.
MAXIMUM_CLEANUP_INTERVAL_SECONDS = 7 * 24 * 60 * 60
MAXIMUM_MODEL_TEMPERATURE = 2.0

# Buying signal: how far (in percent) today's price must sit from an earlier
# average to earn each label. The frontend lets the user change them.
DEFAULT_TREND_SPIKE_PCT = 3.0
DEFAULT_TREND_FALL_PCT = 3.0
DEFAULT_TREND_ROLLING_WINDOW = 3
DEFAULT_TREND_REVERSAL_RATIO = 0.35
DEFAULT_TREND_RELEVANCE_THRESHOLD = 0.50
DEFAULT_TREND_LIMIT = 10
MAXIMUM_TREND_LIMIT = 25
DEFAULT_NEWS_TIMEOUT_SECONDS = 10.0

DEFAULT_BUYING_BEST_PCT = 10.0
DEFAULT_BUYING_GOOD_PCT = 3.0
DEFAULT_BUYING_BAD_PCT = 3.0
DEFAULT_BUYING_TERRIBLE_PCT = 10.0

ENV_FILE_PATH = "APP_ENV_FILE"
ENV_PROJECT_NAME = "APP_PROJECT_NAME"
ENV_DEFAULT_MODEL = "APP_DEFAULT_MODEL"
ENV_MODEL_TIMEOUT_SECONDS = "APP_MODEL_TIMEOUT_SECONDS"
ENV_MODEL_CONTEXT_TOKENS = "APP_MODEL_CONTEXT_TOKENS"
ENV_MODEL_MAX_OUTPUT_TOKENS = "APP_MODEL_MAX_OUTPUT_TOKENS"
ENV_MODEL_TEMPERATURE = "APP_MODEL_TEMPERATURE"
ENV_MODEL_KEEP_ALIVE = "APP_MODEL_KEEP_ALIVE"
ENV_LOG_DIRECTORY = "APP_LOG_DIRECTORY"
ENV_LOG_LEVEL = "APP_LOG_LEVEL"
ENV_LOG_MAX_BYTES = "APP_LOG_MAX_BYTES"
ENV_LOG_BACKUP_COUNT = "APP_LOG_BACKUP_COUNT"
ENV_CORS_ORIGINS = "APP_CORS_ORIGINS"
ENV_AI_OVERVIEW_ENABLED = "APP_AI_OVERVIEW_ENABLED"
ENV_API_DOCS_ENABLED = "APP_API_DOCS_ENABLED"
ENV_RATE_LIMIT_RUNS_PER_MINUTE = "APP_RATE_LIMIT_RUNS_PER_MINUTE"
ENV_RATE_LIMIT_LOOKUPS_PER_MINUTE = "APP_RATE_LIMIT_LOOKUPS_PER_MINUTE"
ENV_MAXIMUM_CONCURRENT_RUNS = "APP_MAX_CONCURRENT_RUNS"
ENV_MARKET_ARTIFACT_MAX_AGE_SECONDS = "APP_MARKET_ARTIFACT_MAX_AGE_SECONDS"
ENV_ARTIFACT_CLEANUP_INTERVAL_SECONDS = "APP_ARTIFACT_CLEANUP_INTERVAL_SECONDS"
ENV_ARTIFACTS_DIRECTORY = "APP_ARTIFACTS_DIRECTORY"
ENV_MARKET_WARMUP_ENABLED = "APP_MARKET_WARMUP_ENABLED"
ENV_TREND_SPIKE_PCT = "APP_TREND_DEFAULT_SPIKE_PCT"
ENV_TREND_FALL_PCT = "APP_TREND_DEFAULT_FALL_PCT"
ENV_TREND_ROLLING_WINDOW = "APP_TREND_ROLLING_WINDOW"
ENV_TREND_REVERSAL_RATIO = "APP_TREND_REVERSAL_RATIO"
ENV_TREND_RELEVANCE_THRESHOLD = "APP_TREND_RELEVANCE_THRESHOLD"
ENV_TREND_LIMIT = "APP_TREND_DEFAULT_LIMIT"
ENV_NEWS_TIMEOUT_SECONDS = "APP_NEWS_TIMEOUT_SECONDS"
ENV_BUYING_BEST_PCT = "APP_BUYING_SIGNAL_BEST_PCT"
ENV_BUYING_GOOD_PCT = "APP_BUYING_SIGNAL_GOOD_PCT"
ENV_BUYING_BAD_PCT = "APP_BUYING_SIGNAL_BAD_PCT"
ENV_BUYING_TERRIBLE_PCT = "APP_BUYING_SIGNAL_TERRIBLE_PCT"

_KEY_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_INLINE_COMMENT_PATTERN = re.compile(r"\s+#.*$")


@dataclass(frozen=True)
class BuyingBenchmarks:
    """
    Percent distance of today's price from an earlier average, per label.

    Best      at least best_pct cheaper than the average
    Good      at least good_pct cheaper (and not Best)
    Okay      anything between Good and Bad
    Bad       at least bad_pct pricier
    Terrible  at least terrible_pct pricier
    """

    best_pct: float
    good_pct: float
    bad_pct: float
    terrible_pct: float

    def to_dict(self) -> dict[str, float]:
        """The benchmarks as plain data for responses."""
        return {
            "best_pct": self.best_pct,
            "good_pct": self.good_pct,
            "bad_pct": self.bad_pct,
            "terrible_pct": self.terrible_pct,
        }


DEFAULT_BUYING_BENCHMARKS = BuyingBenchmarks(
    best_pct=DEFAULT_BUYING_BEST_PCT,
    good_pct=DEFAULT_BUYING_GOOD_PCT,
    bad_pct=DEFAULT_BUYING_BAD_PCT,
    terrible_pct=DEFAULT_BUYING_TERRIBLE_PCT,
)


def are_benchmarks_consistent(benchmarks: BuyingBenchmarks) -> bool:
    """All positive, and the milder label never needs more than the stronger one."""

    return (
        0 < benchmarks.good_pct <= benchmarks.best_pct
        and 0 < benchmarks.bad_pct <= benchmarks.terrible_pct
    )


@dataclass(frozen=True)
class Settings:
    """Every tunable value, read once at startup and never changed afterwards."""

    project_name: str
    application_description: str
    application_version: str
    allowed_cors_origins: tuple[str, ...]
    log_directory: Path
    system_log_file_name: str
    log_level: str
    log_file_maximum_bytes: int
    log_file_backup_count: int
    ai_overview_enabled: bool
    api_docs_enabled: bool
    rate_limit_runs_per_minute: int
    rate_limit_lookups_per_minute: int
    maximum_concurrent_runs: int
    configured_default_model_id: str | None
    model_timeout_seconds: float
    model_context_tokens: int
    model_max_output_tokens: int
    model_temperature: float
    model_keep_alive: str
    artifacts_directory: Path
    market_artifact_max_age_seconds: float
    artifact_cleanup_interval_seconds: float
    market_warmup_enabled: bool
    buying_benchmarks: BuyingBenchmarks
    trend_default_spike_pct: float
    trend_default_fall_pct: float
    trend_rolling_window: int
    trend_reversal_ratio: float
    trend_relevance_threshold: float
    trend_default_limit: int
    news_timeout_seconds: float
    # The env file the values came from, or None when there is none.
    env_file_path: Path | None = None

    @property
    def application_title(self) -> str:
        """The API's display name."""
        return f"{self.project_name} API"

    @property
    def system_log_path(self) -> Path:
        """Where the system log file is written."""
        return self.log_directory / self.system_log_file_name


# ---------------------------------------------------------------------------
# The .env file
# ---------------------------------------------------------------------------


def _parse_env_value(raw_value: str) -> str:
    """Strip quotes or a trailing comment from one env file value."""
    stripped_value = raw_value.strip()
    if len(stripped_value) >= 2 and stripped_value[0] == stripped_value[-1] and stripped_value[0] in "\"'":
        return stripped_value[1:-1]
    return _INLINE_COMMENT_PATTERN.sub("", stripped_value).strip()


def parse_env_file_text(file_text: str) -> dict[str, str]:
    """The NAME=value pairs of an env file's text. Malformed lines are skipped."""

    parsed_values: dict[str, str] = {}
    for line_number, raw_line in enumerate(file_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line.removeprefix("export ").lstrip()

        key, separator, raw_value = line.partition("=")
        key = key.strip()
        if not separator or not _KEY_PATTERN.match(key):
            logger.warning("Ignoring line %d of the env file: not NAME=value", line_number)
            continue
        parsed_values[key] = _parse_env_value(raw_value)
    return parsed_values


def apply_env_file(
    env_file_path: Path,
    environment: MutableMapping[str, str] | None = None,
) -> list[str]:
    """
    Put the file's values into the environment, never replacing a variable
    that is already set. Returns the names that were applied.
    """

    target_environment = os.environ if environment is None else environment

    try:
        file_text = env_file_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    except (OSError, UnicodeDecodeError) as exc:
        logger.warning("Could not read the env file %s: %s", env_file_path, exc)
        return []

    applied_names: list[str] = []
    for name, value in parse_env_file_text(file_text).items():
        if name not in target_environment:
            target_environment[name] = value
            applied_names.append(name)
    return applied_names


def _resolve_env_file_path() -> Path:
    """Pick the env file: APP_ENV_FILE, else Backend/.env."""
    raw_value = os.environ.get(ENV_FILE_PATH)
    if raw_value and raw_value.strip():
        return Path(raw_value.strip()).expanduser().resolve()
    return BACKEND_ROOT_DIRECTORY / ".env"


# ---------------------------------------------------------------------------
# Reading single values
# ---------------------------------------------------------------------------


def _read_positive_number(
    variable_name: str, default_value: float, *, as_integer: bool = False
) -> float | int:
    """Read a number above zero, falling back to the default."""
    raw_value = os.environ.get(variable_name)
    if raw_value is None or not raw_value.strip():
        return default_value

    try:
        parsed_value = int(raw_value) if as_integer else float(raw_value)
    except ValueError:
        logger.warning(
            "Ignoring invalid %s value %r, using %s",
            variable_name,
            raw_value,
            default_value,
        )
        return default_value

    if parsed_value <= 0:
        logger.warning(
            "Ignoring non-positive %s value %r, using %s",
            variable_name,
            raw_value,
            default_value,
        )
        return default_value
    return parsed_value


def _read_count(variable_name: str, default_value: int) -> int:
    """A whole number of at least 1."""

    return max(int(_read_positive_number(variable_name, default_value, as_integer=True)), 1)


def _read_temperature() -> float:
    """Read the model temperature within its allowed range."""
    raw_value = os.environ.get(ENV_MODEL_TEMPERATURE)
    if raw_value is None or not raw_value.strip():
        return DEFAULT_MODEL_TEMPERATURE

    try:
        parsed_value = float(raw_value)
    except ValueError:
        parsed_value = -1.0

    if not 0.0 <= parsed_value <= MAXIMUM_MODEL_TEMPERATURE:
        logger.warning(
            "Ignoring invalid %s value %r (use 0 to %s), using %s",
            ENV_MODEL_TEMPERATURE,
            raw_value,
            MAXIMUM_MODEL_TEMPERATURE,
            DEFAULT_MODEL_TEMPERATURE,
        )
        return DEFAULT_MODEL_TEMPERATURE
    return parsed_value


def _read_keep_alive() -> str:
    """Read how long Ollama keeps a model loaded."""
    raw_value = os.environ.get(ENV_MODEL_KEEP_ALIVE, "").strip()
    if not raw_value:
        return DEFAULT_MODEL_KEEP_ALIVE
    # Ollama accepts a duration such as 30m or 1h, a number of seconds, or -1.
    if re.fullmatch(r"-1|\d+(\.\d+)?[smh]?", raw_value):
        return raw_value
    logger.warning(
        "Ignoring invalid %s value %r, using %s",
        ENV_MODEL_KEEP_ALIVE,
        raw_value,
        DEFAULT_MODEL_KEEP_ALIVE,
    )
    return DEFAULT_MODEL_KEEP_ALIVE


def _read_log_level() -> str:
    """Read the log level, accepting only known names."""
    raw_value = os.environ.get(ENV_LOG_LEVEL, DEFAULT_LOG_LEVEL).strip().upper()
    if raw_value in VALID_LOG_LEVELS:
        return raw_value
    logger.warning(
        "Ignoring invalid %s value %r, using %s",
        ENV_LOG_LEVEL,
        raw_value,
        DEFAULT_LOG_LEVEL,
    )
    return DEFAULT_LOG_LEVEL


def _read_cors_origins() -> tuple[str, ...]:
    """Read the allowed web origins, refusing the wildcard."""
    raw_value = os.environ.get(ENV_CORS_ORIGINS)
    if raw_value is None or not raw_value.strip():
        return DEFAULT_ALLOWED_CORS_ORIGINS

    configured_origins = tuple(
        origin.strip().rstrip("/")
        for origin in raw_value.split(",")
        if origin.strip()
    )
    # A wildcard would let any website call this API from a visitor's browser.
    safe_origins = tuple(origin for origin in configured_origins if origin != "*")
    if len(safe_origins) != len(configured_origins):
        logger.warning("Ignoring the wildcard origin in %s", ENV_CORS_ORIGINS)
    return safe_origins or DEFAULT_ALLOWED_CORS_ORIGINS


def _read_log_directory() -> Path:
    """Read the log folder, defaulting to Backend/logs."""
    raw_value = os.environ.get(ENV_LOG_DIRECTORY)
    if raw_value is None or not raw_value.strip():
        return BACKEND_ROOT_DIRECTORY / "logs"
    return Path(raw_value.strip()).expanduser().resolve()


def _read_artifacts_directory() -> Path:
    """Read the saved data folder, defaulting to Backend/artifacts."""
    raw_value = os.environ.get(ENV_ARTIFACTS_DIRECTORY, "").strip()
    if not raw_value:
        return BACKEND_ROOT_DIRECTORY / "artifacts"
    # A relative path means relative to Backend, wherever the server is started.
    return (BACKEND_ROOT_DIRECTORY / Path(raw_value).expanduser()).resolve()


def _read_switch(variable_name: str, default_value: bool) -> bool:
    """Read a true or false setting."""
    raw_value = os.environ.get(variable_name, "").strip().lower()
    if not raw_value:
        return default_value
    if raw_value in ("true", "1", "yes", "on"):
        return True
    if raw_value in ("false", "0", "no", "off"):
        return False
    logger.warning(
        "Ignoring invalid %s value %r, using %s", variable_name, raw_value, default_value
    )
    return default_value


def _read_kill_switch(variable_name: str) -> bool:
    """On when unset; otherwise only a clear yes keeps it on, so a typo switches it off."""

    raw_value = os.environ.get(variable_name, "").strip().lower()
    if not raw_value or raw_value in ("true", "1", "yes", "on"):
        return True
    if raw_value not in ("false", "0", "no", "off"):
        logger.warning("Unrecognised %s value %r: treating it as false", variable_name, raw_value)
    return False


def _read_project_name() -> str:
    """Read the project name shown in titles and reports."""
    raw_value = os.environ.get(ENV_PROJECT_NAME, "").strip()
    return raw_value or DEFAULT_PROJECT_NAME


def _read_buying_benchmarks() -> BuyingBenchmarks:
    """Read the buying signal percentages, using defaults if inconsistent."""
    benchmarks = BuyingBenchmarks(
        best_pct=float(_read_positive_number(ENV_BUYING_BEST_PCT, DEFAULT_BUYING_BEST_PCT)),
        good_pct=float(_read_positive_number(ENV_BUYING_GOOD_PCT, DEFAULT_BUYING_GOOD_PCT)),
        bad_pct=float(_read_positive_number(ENV_BUYING_BAD_PCT, DEFAULT_BUYING_BAD_PCT)),
        terrible_pct=float(
            _read_positive_number(ENV_BUYING_TERRIBLE_PCT, DEFAULT_BUYING_TERRIBLE_PCT)
        ),
    )
    if not are_benchmarks_consistent(benchmarks):
        logger.warning(
            "The buying signal benchmarks %s are inconsistent (Good must not "
            "exceed Best, and Bad must not exceed Terrible). Using the defaults.",
            benchmarks.to_dict(),
        )
        return DEFAULT_BUYING_BENCHMARKS
    return benchmarks


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------


def load_settings() -> Settings:
    """Load the env file and build the settings from the environment."""
    env_file_path = _resolve_env_file_path()
    apply_env_file(env_file_path)

    configured_model_id = os.environ.get(ENV_DEFAULT_MODEL)

    return Settings(
        project_name=_read_project_name(),
        application_description=APPLICATION_DESCRIPTION,
        application_version=APPLICATION_VERSION,
        allowed_cors_origins=_read_cors_origins(),
        log_directory=_read_log_directory(),
        system_log_file_name=SYSTEM_LOG_FILE_NAME,
        log_level=_read_log_level(),
        log_file_maximum_bytes=int(
            _read_positive_number(
                ENV_LOG_MAX_BYTES, DEFAULT_LOG_FILE_MAXIMUM_BYTES, as_integer=True
            )
        ),
        log_file_backup_count=int(
            _read_positive_number(
                ENV_LOG_BACKUP_COUNT, DEFAULT_LOG_FILE_BACKUP_COUNT, as_integer=True
            )
        ),
        ai_overview_enabled=_read_kill_switch(ENV_AI_OVERVIEW_ENABLED),
        api_docs_enabled=_read_switch(ENV_API_DOCS_ENABLED, False),
        rate_limit_runs_per_minute=_read_count(
            ENV_RATE_LIMIT_RUNS_PER_MINUTE, DEFAULT_RATE_LIMIT_RUNS_PER_MINUTE
        ),
        rate_limit_lookups_per_minute=_read_count(
            ENV_RATE_LIMIT_LOOKUPS_PER_MINUTE, DEFAULT_RATE_LIMIT_LOOKUPS_PER_MINUTE
        ),
        maximum_concurrent_runs=_read_count(
            ENV_MAXIMUM_CONCURRENT_RUNS, DEFAULT_MAXIMUM_CONCURRENT_RUNS
        ),
        configured_default_model_id=(
            configured_model_id.strip() if configured_model_id else None
        ),
        model_timeout_seconds=float(
            _read_positive_number(
                ENV_MODEL_TIMEOUT_SECONDS, DEFAULT_MODEL_TIMEOUT_SECONDS
            )
        ),
        model_context_tokens=int(
            _read_positive_number(
                ENV_MODEL_CONTEXT_TOKENS, DEFAULT_MODEL_CONTEXT_TOKENS, as_integer=True
            )
        ),
        model_max_output_tokens=int(
            _read_positive_number(
                ENV_MODEL_MAX_OUTPUT_TOKENS,
                DEFAULT_MODEL_MAX_OUTPUT_TOKENS,
                as_integer=True,
            )
        ),
        model_temperature=_read_temperature(),
        model_keep_alive=_read_keep_alive(),
        artifacts_directory=_read_artifacts_directory(),
        market_artifact_max_age_seconds=float(
            _read_positive_number(
                ENV_MARKET_ARTIFACT_MAX_AGE_SECONDS,
                DEFAULT_MARKET_ARTIFACT_MAX_AGE_SECONDS,
            )
        ),
        artifact_cleanup_interval_seconds=min(
            float(
                _read_positive_number(
                    ENV_ARTIFACT_CLEANUP_INTERVAL_SECONDS,
                    DEFAULT_ARTIFACT_CLEANUP_INTERVAL_SECONDS,
                )
            ),
            MAXIMUM_CLEANUP_INTERVAL_SECONDS,
        ),
        market_warmup_enabled=_read_switch(ENV_MARKET_WARMUP_ENABLED, True),
        buying_benchmarks=_read_buying_benchmarks(),
        trend_default_spike_pct=float(
            _read_positive_number(ENV_TREND_SPIKE_PCT, DEFAULT_TREND_SPIKE_PCT)
        ),
        trend_default_fall_pct=float(
            _read_positive_number(ENV_TREND_FALL_PCT, DEFAULT_TREND_FALL_PCT)
        ),
        trend_rolling_window=int(
            _read_positive_number(ENV_TREND_ROLLING_WINDOW, DEFAULT_TREND_ROLLING_WINDOW)
        ),
        trend_reversal_ratio=float(
            _read_positive_number(ENV_TREND_REVERSAL_RATIO, DEFAULT_TREND_REVERSAL_RATIO)
        ),
        trend_relevance_threshold=float(
            _read_positive_number(ENV_TREND_RELEVANCE_THRESHOLD, DEFAULT_TREND_RELEVANCE_THRESHOLD)
        ),
        trend_default_limit=min(
            max(int(_read_positive_number(ENV_TREND_LIMIT, DEFAULT_TREND_LIMIT)), 1),
            MAXIMUM_TREND_LIMIT,
        ),
        news_timeout_seconds=float(
            _read_positive_number(ENV_NEWS_TIMEOUT_SECONDS, DEFAULT_NEWS_TIMEOUT_SECONDS)
        ),
        env_file_path=env_file_path if env_file_path.is_file() else None,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """The process-wide settings. Read once; call reset_settings_cache in tests."""

    return load_settings()


def reset_settings_cache() -> None:
    """Forget the loaded settings so they are read again (used by tests)."""
    get_settings.cache_clear()
