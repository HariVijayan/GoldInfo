import pytest

from main.core.config import settings as settings_module
from main.core.config.settings import (
    DEFAULT_ALLOWED_CORS_ORIGINS,
    DEFAULT_MODEL_TIMEOUT_SECONDS,
    apply_env_file,
    get_settings,
    load_settings,
    parse_env_file_text,
    reset_settings_cache,
)


def test_defaults_are_safe_and_complete():
    settings = load_settings()

    assert settings.log_level == "INFO"
    assert settings.allowed_cors_origins == DEFAULT_ALLOWED_CORS_ORIGINS
    assert settings.system_log_path.name == "systemlog.txt"
    assert settings.configured_default_model_id is None


def test_values_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("APP_LOG_LEVEL", "debug")
    monkeypatch.setenv("APP_DEFAULT_MODEL", " llama3.2:3b ")

    settings = load_settings()

    assert settings.log_level == "DEBUG"
    assert settings.configured_default_model_id == "llama3.2:3b"


@pytest.mark.parametrize("raw_value", ["abc", "-5", "0", ""])
def test_bad_numbers_fall_back_to_the_default(monkeypatch, raw_value):
    monkeypatch.setenv("APP_MODEL_TIMEOUT_SECONDS", raw_value)

    assert load_settings().model_timeout_seconds == DEFAULT_MODEL_TIMEOUT_SECONDS


def test_bad_log_level_and_boolean_fall_back(monkeypatch):
    monkeypatch.setenv("APP_LOG_LEVEL", "LOUD")

    settings = load_settings()

    assert settings.log_level == "INFO"


def test_cors_origins_are_trimmed_and_wildcard_is_refused(monkeypatch):
    monkeypatch.setenv("APP_CORS_ORIGINS", "https://a.example/, *, https://b.example")

    assert load_settings().allowed_cors_origins == ("https://a.example", "https://b.example")


def test_only_a_wildcard_falls_back_to_the_defaults(monkeypatch):
    monkeypatch.setenv("APP_CORS_ORIGINS", "*")

    assert load_settings().allowed_cors_origins == DEFAULT_ALLOWED_CORS_ORIGINS


def test_settings_are_cached_until_reset(monkeypatch):
    first_settings = get_settings()
    monkeypatch.setenv("APP_LOG_LEVEL", "ERROR")

    assert get_settings() is first_settings
    reset_settings_cache()
    assert get_settings().log_level == "ERROR"


def test_log_paths_live_in_the_log_directory(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_LOG_DIRECTORY", str(tmp_path / "custom"))

    settings = load_settings()

    assert settings.system_log_path.parent == (tmp_path / "custom").resolve()
    assert settings.system_log_path.name == settings_module.SYSTEM_LOG_FILE_NAME


def test_model_tuning_defaults():
    settings = load_settings()

    assert settings.model_context_tokens == 8192
    assert settings.model_max_output_tokens == 800
    assert settings.model_temperature == 0.2
    assert settings.model_keep_alive == "30m"


def test_model_tuning_values_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("APP_MODEL_CONTEXT_TOKENS", "4096")
    monkeypatch.setenv("APP_MODEL_MAX_OUTPUT_TOKENS", "500")
    monkeypatch.setenv("APP_MODEL_TEMPERATURE", "0")
    monkeypatch.setenv("APP_MODEL_KEEP_ALIVE", "1h")

    settings = load_settings()

    assert (settings.model_context_tokens, settings.model_max_output_tokens) == (4096, 500)
    assert settings.model_temperature == 0.0  # zero is a valid, literal setting
    assert settings.model_keep_alive == "1h"


@pytest.mark.parametrize("bad_temperature", ["hot", "-1", "3"])
def test_a_bad_temperature_falls_back(monkeypatch, bad_temperature):
    monkeypatch.setenv("APP_MODEL_TEMPERATURE", bad_temperature)

    assert load_settings().model_temperature == 0.2


@pytest.mark.parametrize("bad_keep_alive", ["forever", "30 minutes", "m30"])
def test_a_bad_keep_alive_falls_back(monkeypatch, bad_keep_alive):
    monkeypatch.setenv("APP_MODEL_KEEP_ALIVE", bad_keep_alive)

    assert load_settings().model_keep_alive == "30m"


def test_values_come_from_the_env_file_but_real_variables_win(tmp_path, monkeypatch):
    env_file = tmp_path / "custom.env"
    env_file.write_text("APP_MODEL_TIMEOUT_SECONDS=111\nAPP_MODEL_CONTEXT_TOKENS=2048\n")
    monkeypatch.setenv("APP_ENV_FILE", str(env_file))
    monkeypatch.setenv("APP_MODEL_CONTEXT_TOKENS", "6000")

    settings = load_settings()

    assert settings.model_timeout_seconds == 111.0  # from the file
    assert settings.model_context_tokens == 6000  # the real variable wins
    assert settings.env_file_path == env_file.resolve()
    monkeypatch.delenv("APP_MODEL_TIMEOUT_SECONDS", raising=False)  # applied by the loader


def test_a_missing_env_file_is_not_an_error():
    assert load_settings().env_file_path is None


def test_plain_pairs_comments_and_blank_lines():
    parsed = parse_env_file_text("# a comment\n\nFIRST=1\n  SECOND = two words  \n")

    assert parsed == {"FIRST": "1", "SECOND": "two words"}


def test_quotes_are_removed_and_inline_comments_cut():
    parsed = parse_env_file_text(
        'QUOTED="keep # this"\nSINGLE=\'x y\'\nTRAILING=30m # half an hour\nEMPTY=\nURL=http://host:1/a#b'
    )

    assert parsed["QUOTED"] == "keep # this"
    assert parsed["SINGLE"] == "x y"
    assert parsed["TRAILING"] == "30m"
    assert parsed["EMPTY"] == ""
    assert parsed["URL"] == "http://host:1/a#b"  # a # without a space before it is part of the value


def test_export_prefix_is_accepted_and_malformed_lines_are_skipped():
    parsed = parse_env_file_text("export KEPT=yes\nno equals sign\n9BAD=1\n=novalue\nGOOD=1")

    assert parsed == {"KEPT": "yes", "GOOD": "1"}


def test_apply_sets_new_names_and_never_replaces_existing_ones(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("NEW_NAME=from-file\nEXISTING_NAME=from-file\n")
    environment = {"EXISTING_NAME": "from-shell"}

    applied = apply_env_file(env_file, environment)

    assert applied == ["NEW_NAME"]
    assert environment == {"EXISTING_NAME": "from-shell", "NEW_NAME": "from-file"}


def test_a_missing_file_applies_nothing(tmp_path):
    environment: dict[str, str] = {}

    assert apply_env_file(tmp_path / "missing.env", environment) == []
    assert environment == {}


def test_an_unreadable_file_applies_nothing(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_bytes(b"\xff\xfe\x00not utf-8 \x80")
    environment: dict[str, str] = {}

    assert apply_env_file(env_file, environment) == []



def test_the_project_name_defaults_and_can_be_changed(monkeypatch):
    assert load_settings().project_name == "Gold Trends"
    assert load_settings().application_title == "Gold Trends API"

    monkeypatch.setenv("APP_PROJECT_NAME", "  Bullion Watch ")

    assert load_settings().project_name == "Bullion Watch"
    assert load_settings().application_title == "Bullion Watch API"


def test_the_buying_signal_benchmarks_default_to_the_documented_values():
    benchmarks = load_settings().buying_benchmarks

    assert benchmarks.to_dict() == {"best_pct": 10.0, "good_pct": 3.0, "bad_pct": 3.0, "terrible_pct": 10.0}


def test_the_buying_signal_benchmarks_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("APP_BUYING_SIGNAL_BEST_PCT", "50")
    monkeypatch.setenv("APP_BUYING_SIGNAL_GOOD_PCT", "20")
    monkeypatch.setenv("APP_BUYING_SIGNAL_BAD_PCT", "15")
    monkeypatch.setenv("APP_BUYING_SIGNAL_TERRIBLE_PCT", "40")

    assert load_settings().buying_benchmarks.to_dict() == {
        "best_pct": 50.0, "good_pct": 20.0, "bad_pct": 15.0, "terrible_pct": 40.0,
    }


@pytest.mark.parametrize(
    "inconsistent",
    [
        {"APP_BUYING_SIGNAL_BEST_PCT": "2", "APP_BUYING_SIGNAL_GOOD_PCT": "5"},       # Good above Best
        {"APP_BUYING_SIGNAL_BAD_PCT": "12", "APP_BUYING_SIGNAL_TERRIBLE_PCT": "8"},   # Bad above Terrible
        {"APP_BUYING_SIGNAL_BEST_PCT": "-5"},                                          # not positive
        {"APP_BUYING_SIGNAL_GOOD_PCT": "abc"},                                         # not a number
    ],
)
def test_inconsistent_benchmarks_fall_back_to_the_defaults_together(monkeypatch, inconsistent):
    for name, value in inconsistent.items():
        monkeypatch.setenv(name, value)

    benchmarks = load_settings().buying_benchmarks

    assert benchmarks.to_dict() == {"best_pct": 10.0, "good_pct": 3.0, "bad_pct": 3.0, "terrible_pct": 10.0}


def test_benchmark_consistency_rule():
    from main.core.config.settings import BuyingBenchmarks, are_benchmarks_consistent

    assert are_benchmarks_consistent(BuyingBenchmarks(10, 3, 3, 10))
    assert are_benchmarks_consistent(BuyingBenchmarks(5, 5, 5, 5))  # equal is allowed
    assert not are_benchmarks_consistent(BuyingBenchmarks(3, 10, 3, 10))
    assert not are_benchmarks_consistent(BuyingBenchmarks(10, 0, 3, 10))


def test_public_server_protections_are_on_by_default():
    settings = load_settings()

    assert settings.ai_overview_enabled is True and settings.api_docs_enabled is False
    assert (
        settings.rate_limit_runs_per_minute,
        settings.rate_limit_lookups_per_minute,
        settings.maximum_concurrent_runs,
    ) == (30, 120, 4)


def test_protection_settings_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("APP_AI_OVERVIEW_ENABLED", "false")
    monkeypatch.setenv("APP_MAX_CONCURRENT_RUNS", "0.5")

    settings = load_settings()

    assert settings.ai_overview_enabled is False
    assert settings.maximum_concurrent_runs == 4  # not a whole number


@pytest.mark.parametrize("value, enabled", [
    ("", True), ("true", True), ("ON", True), ("1", True),
    ("false", False), ("False", False), ("0", False), ("off", False), ("fasle", False), ("disabled", False),
])
def test_the_kill_switch_stays_on_only_for_a_clear_yes(monkeypatch, value, enabled):
    monkeypatch.setenv("APP_AI_OVERVIEW_ENABLED", value)

    assert load_settings().ai_overview_enabled is enabled
