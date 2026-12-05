import pytest

from main.core.config import settings as settings_module
from main.core.config.settings import (
    DEFAULT_ALLOWED_CORS_ORIGINS,
    DEFAULT_MODEL_TIMEOUT_SECONDS,
    get_settings,
    load_settings,
    reset_settings_cache,
)


def test_defaults_are_safe_and_complete():
    settings = load_settings()

    assert settings.log_level == "INFO"
    assert settings.allowed_cors_origins == DEFAULT_ALLOWED_CORS_ORIGINS
    assert settings.system_log_path.name == "systemlog.txt"
    assert settings.audit_log_enabled is True
    assert settings.configured_default_model_id is None


def test_values_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("GOLDINFO_LOG_LEVEL", "debug")
    monkeypatch.setenv("GOLDINFO_DEFAULT_MODEL", " llama3.2:3b ")
    monkeypatch.setenv("GOLDINFO_AUDIT_LOG_ENABLED", "off")
    monkeypatch.setenv("GOLDINFO_MAX_REQUEST_BODY_BYTES", "2048")

    settings = load_settings()

    assert settings.log_level == "DEBUG"
    assert settings.configured_default_model_id == "llama3.2:3b"
    assert settings.audit_log_enabled is False
    assert settings.maximum_request_body_bytes == 2048


@pytest.mark.parametrize("raw_value", ["abc", "-5", "0", ""])
def test_bad_numbers_fall_back_to_the_default(monkeypatch, raw_value):
    monkeypatch.setenv("GOLDINFO_MODEL_TIMEOUT_SECONDS", raw_value)

    assert load_settings().model_timeout_seconds == DEFAULT_MODEL_TIMEOUT_SECONDS


def test_bad_log_level_and_boolean_fall_back(monkeypatch):
    monkeypatch.setenv("GOLDINFO_LOG_LEVEL", "LOUD")
    monkeypatch.setenv("GOLDINFO_AUDIT_LOG_ENABLED", "maybe")

    settings = load_settings()

    assert settings.log_level == "INFO"
    assert settings.audit_log_enabled is True


def test_cors_origins_are_trimmed_and_wildcard_is_refused(monkeypatch):
    monkeypatch.setenv("GOLDINFO_CORS_ORIGINS", "https://a.example/, *, https://b.example")

    assert load_settings().allowed_cors_origins == ("https://a.example", "https://b.example")


def test_only_a_wildcard_falls_back_to_the_defaults(monkeypatch):
    monkeypatch.setenv("GOLDINFO_CORS_ORIGINS", "*")

    assert load_settings().allowed_cors_origins == DEFAULT_ALLOWED_CORS_ORIGINS


def test_settings_are_cached_until_reset(monkeypatch):
    first_settings = get_settings()
    monkeypatch.setenv("GOLDINFO_LOG_LEVEL", "ERROR")

    assert get_settings() is first_settings
    reset_settings_cache()
    assert get_settings().log_level == "ERROR"


def test_log_paths_live_in_the_log_directory(tmp_path, monkeypatch):
    monkeypatch.setenv("GOLDINFO_LOG_DIRECTORY", str(tmp_path / "custom"))

    settings = load_settings()

    assert settings.system_log_path.parent == (tmp_path / "custom").resolve()
    assert settings.audit_log_database_path.name == settings_module.AUDIT_LOG_DATABASE_FILE_NAME


def test_model_tuning_defaults():
    settings = load_settings()

    assert settings.model_context_tokens == 8192
    assert settings.model_max_output_tokens == 800
    assert settings.model_temperature == 0.2
    assert settings.model_keep_alive == "30m"
    assert settings.prompt_token_budget == 4000


def test_model_tuning_values_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("GOLDINFO_MODEL_CONTEXT_TOKENS", "4096")
    monkeypatch.setenv("GOLDINFO_MODEL_MAX_OUTPUT_TOKENS", "500")
    monkeypatch.setenv("GOLDINFO_MODEL_TEMPERATURE", "0")
    monkeypatch.setenv("GOLDINFO_MODEL_KEEP_ALIVE", "1h")
    monkeypatch.setenv("GOLDINFO_PROMPT_TOKEN_BUDGET", "2500")

    settings = load_settings()

    assert (settings.model_context_tokens, settings.model_max_output_tokens) == (4096, 500)
    assert settings.model_temperature == 0.0  # zero is a valid, literal setting
    assert (settings.model_keep_alive, settings.prompt_token_budget) == ("1h", 2500)


@pytest.mark.parametrize("bad_temperature", ["hot", "-1", "3"])
def test_a_bad_temperature_falls_back(monkeypatch, bad_temperature):
    monkeypatch.setenv("GOLDINFO_MODEL_TEMPERATURE", bad_temperature)

    assert load_settings().model_temperature == 0.2


@pytest.mark.parametrize("bad_keep_alive", ["forever", "30 minutes", "m30"])
def test_a_bad_keep_alive_falls_back(monkeypatch, bad_keep_alive):
    monkeypatch.setenv("GOLDINFO_MODEL_KEEP_ALIVE", bad_keep_alive)

    assert load_settings().model_keep_alive == "30m"


def test_values_come_from_the_env_file_but_real_variables_win(tmp_path, monkeypatch):
    env_file = tmp_path / "custom.env"
    env_file.write_text("GOLDINFO_MODEL_TIMEOUT_SECONDS=111\nGOLDINFO_MODEL_CONTEXT_TOKENS=2048\n")
    monkeypatch.setenv("GOLDINFO_ENV_FILE", str(env_file))
    monkeypatch.setenv("GOLDINFO_MODEL_CONTEXT_TOKENS", "6000")

    settings = load_settings()

    assert settings.model_timeout_seconds == 111.0  # from the file
    assert settings.model_context_tokens == 6000  # the real variable wins
    assert settings.env_file_path == env_file.resolve()
    monkeypatch.delenv("GOLDINFO_MODEL_TIMEOUT_SECONDS", raising=False)  # applied by the loader


def test_a_missing_env_file_is_not_an_error():
    assert load_settings().env_file_path is None
