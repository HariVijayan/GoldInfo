"""
Central application settings.

Every tunable value is read here, once, so the rest of the code never calls
os.environ directly. Values come from real environment variables, else from
the Backend/.env file (see env_file_loader.py), else from the defaults below.
A missing or malformed value falls back to its default and is reported in
the system log; a bad setting must never stop the server from starting.

The variables are documented, with their meaning and defaults, in
Backend/.env itself. GOLDINFO_ENV_FILE points to a different env file.
"""

from __future__ import annotations

import logging
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from main.core.config.env_file_loader import apply_env_file

logger = logging.getLogger("goldinfo.settings")

APPLICATION_TITLE = "GoldInfo API"
APPLICATION_DESCRIPTION = "Local gold price analysis API"
APPLICATION_VERSION = "1.0.0"

BACKEND_ROOT_DIRECTORY = Path(__file__).resolve().parents[3]

SYSTEM_LOG_FILE_NAME = "systemlog.txt"
AUDIT_LOG_DATABASE_FILE_NAME = "auditlog.sqlite3"

VALID_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

DEFAULT_ALLOWED_CORS_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
)
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_LOG_FILE_MAXIMUM_BYTES = 5 * 1024 * 1024
DEFAULT_LOG_FILE_BACKUP_COUNT = 5
DEFAULT_MAXIMUM_REQUEST_BODY_BYTES = 1024 * 1024
DEFAULT_MODEL_TIMEOUT_SECONDS = 300.0
DEFAULT_MODEL_CONTEXT_TOKENS = 8192
DEFAULT_MODEL_MAX_OUTPUT_TOKENS = 800
DEFAULT_MODEL_TEMPERATURE = 0.2
DEFAULT_MODEL_KEEP_ALIVE = "30m"
DEFAULT_PROMPT_TOKEN_BUDGET = 4000
DEFAULT_MARKET_CACHE_TTL_SECONDS = 15 * 60
MAXIMUM_MODEL_TEMPERATURE = 2.0

ENV_FILE_PATH = "GOLDINFO_ENV_FILE"
ENV_DEFAULT_MODEL = "GOLDINFO_DEFAULT_MODEL"
ENV_MODEL_TIMEOUT_SECONDS = "GOLDINFO_MODEL_TIMEOUT_SECONDS"
ENV_MODEL_CONTEXT_TOKENS = "GOLDINFO_MODEL_CONTEXT_TOKENS"
ENV_MODEL_MAX_OUTPUT_TOKENS = "GOLDINFO_MODEL_MAX_OUTPUT_TOKENS"
ENV_MODEL_TEMPERATURE = "GOLDINFO_MODEL_TEMPERATURE"
ENV_MODEL_KEEP_ALIVE = "GOLDINFO_MODEL_KEEP_ALIVE"
ENV_PROMPT_TOKEN_BUDGET = "GOLDINFO_PROMPT_TOKEN_BUDGET"
ENV_LOG_DIRECTORY = "GOLDINFO_LOG_DIRECTORY"
ENV_LOG_LEVEL = "GOLDINFO_LOG_LEVEL"
ENV_LOG_MAX_BYTES = "GOLDINFO_LOG_MAX_BYTES"
ENV_LOG_BACKUP_COUNT = "GOLDINFO_LOG_BACKUP_COUNT"
ENV_AUDIT_LOG_ENABLED = "GOLDINFO_AUDIT_LOG_ENABLED"
ENV_CORS_ORIGINS = "GOLDINFO_CORS_ORIGINS"
ENV_MAX_REQUEST_BODY_BYTES = "GOLDINFO_MAX_REQUEST_BODY_BYTES"
ENV_MARKET_CACHE_TTL_SECONDS = "GOLDINFO_MARKET_CACHE_TTL_SECONDS"

_TRUE_TEXT_VALUES = {"1", "true", "yes", "on"}
_FALSE_TEXT_VALUES = {"0", "false", "no", "off"}


@dataclass(frozen=True)
class Settings:
    application_title: str
    application_description: str
    application_version: str
    allowed_cors_origins: tuple[str, ...]
    log_directory: Path
    system_log_file_name: str
    audit_log_database_file_name: str
    log_level: str
    log_file_maximum_bytes: int
    log_file_backup_count: int
    audit_log_enabled: bool
    maximum_request_body_bytes: int
    configured_default_model_id: str | None
    model_timeout_seconds: float
    model_context_tokens: int
    model_max_output_tokens: int
    model_temperature: float
    model_keep_alive: str
    prompt_token_budget: int
    market_cache_ttl_seconds: float
    # The env file the values came from, or None when there is none.
    env_file_path: Path | None = None

    @property
    def system_log_path(self) -> Path:
        return self.log_directory / self.system_log_file_name

    @property
    def audit_log_database_path(self) -> Path:
        return self.log_directory / self.audit_log_database_file_name


def _read_positive_number(
    variable_name: str, default_value: float, *, as_integer: bool = False
) -> float | int:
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


def _read_temperature() -> float:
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


def _resolve_env_file_path() -> Path:
    raw_value = os.environ.get(ENV_FILE_PATH)
    if raw_value and raw_value.strip():
        return Path(raw_value.strip()).expanduser().resolve()
    return BACKEND_ROOT_DIRECTORY / ".env"


def _read_boolean(variable_name: str, default_value: bool) -> bool:
    raw_value = os.environ.get(variable_name)
    if raw_value is None or not raw_value.strip():
        return default_value

    normalized_value = raw_value.strip().lower()
    if normalized_value in _TRUE_TEXT_VALUES:
        return True
    if normalized_value in _FALSE_TEXT_VALUES:
        return False

    logger.warning(
        "Ignoring invalid %s value %r, using %s",
        variable_name,
        raw_value,
        default_value,
    )
    return default_value


def _read_log_level() -> str:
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
    raw_value = os.environ.get(ENV_LOG_DIRECTORY)
    if raw_value is None or not raw_value.strip():
        return BACKEND_ROOT_DIRECTORY / "logs"
    return Path(raw_value.strip()).expanduser().resolve()


def load_settings() -> Settings:
    env_file_path = _resolve_env_file_path()
    apply_env_file(env_file_path)

    configured_model_id = os.environ.get(ENV_DEFAULT_MODEL)

    return Settings(
        application_title=APPLICATION_TITLE,
        application_description=APPLICATION_DESCRIPTION,
        application_version=APPLICATION_VERSION,
        allowed_cors_origins=_read_cors_origins(),
        log_directory=_read_log_directory(),
        system_log_file_name=SYSTEM_LOG_FILE_NAME,
        audit_log_database_file_name=AUDIT_LOG_DATABASE_FILE_NAME,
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
        audit_log_enabled=_read_boolean(ENV_AUDIT_LOG_ENABLED, True),
        maximum_request_body_bytes=int(
            _read_positive_number(
                ENV_MAX_REQUEST_BODY_BYTES,
                DEFAULT_MAXIMUM_REQUEST_BODY_BYTES,
                as_integer=True,
            )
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
        prompt_token_budget=int(
            _read_positive_number(
                ENV_PROMPT_TOKEN_BUDGET, DEFAULT_PROMPT_TOKEN_BUDGET, as_integer=True
            )
        ),
        market_cache_ttl_seconds=float(
            _read_positive_number(
                ENV_MARKET_CACHE_TTL_SECONDS, DEFAULT_MARKET_CACHE_TTL_SECONDS
            )
        ),
        env_file_path=env_file_path if env_file_path.is_file() else None,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """The process-wide settings. Read once; call reset_settings_cache in tests."""

    return load_settings()


def reset_settings_cache() -> None:
    get_settings.cache_clear()
