# Backend code reference

Every module in `main/`, generated from the source. Behaviour is explained in the other documents.

## `main/api/analysis/analysis_router.py`

Price analysis endpoints: the request body, one plain request and one live stream.

| Constant | Value |
| --- | --- |
| `ANALYSIS_MESSAGE` | `"Price analysis generated."` |
| `ANALYSIS_CODE` | `"ANALYSIS_GENERATED"` |

| Class or function | Purpose |
| --- | --- |
| `class AnalysisRequest` | The accepted body of a price analysis request; unknown keys are refused. Fields: period, model, ai_overview_enabled, retail_charge_pct. |
| `_run_in_slot()` | Run the price analysis while holding one of the server's run slots. |
| `_run(request, progress_handler)` | Hand the request's values to the price analysis service. |
| `create_analysis(request)` | Answer one price analysis request with the finished result. |
| `create_analysis_stream(request)` | Stream the price analysis as server-sent events while it runs. |

## `main/api/api_routes.py`

Central registry of every backend URL path.

The routers register their handlers against these constants, and the
frontend mirrors them in Frontend/src/api/apiRoutes.ts. Change a path here
first, then update the frontend mirror.

| Constant | Value |
| --- | --- |
| `API_PREFIX` | `"/api"` |
| `ROUTE_HEALTH` | `f"{API_PREFIX}/health"` |
| `ROUTE_MODELS` | `f"{API_PREFIX}/models"` |
| `ROUTE_ANALYZE` | `f"{API_PREFIX}/analyze"` |
| `ROUTE_ANALYZE_STREAM` | `f"{API_PREFIX}/analyze/stream"` |
| `ROUTE_TREND` | `f"{API_PREFIX}/trend"` |
| `ROUTE_TREND_STREAM` | `f"{API_PREFIX}/trend/stream"` |
| `ROUTE_FORECAST` | `f"{API_PREFIX}/forecast"` |
| `ROUTE_FORECAST_STREAM` | `f"{API_PREFIX}/forecast/stream"` |
| `ROUTE_SAVINGS` | `f"{API_PREFIX}/savings"` |
| `ROUTE_SAVINGS_STREAM` | `f"{API_PREFIX}/savings/stream"` |
| `ROUTE_SAVINGS_DATA_RANGE` | `f"{API_PREFIX}/savings/data-range"` |
| `ROUTE_SAVINGS_MONTHLY` | `f"{API_PREFIX}/savings/monthly"` |
| `ROUTE_SAVINGS_MONTHLY_STREAM` | `f"{API_PREFIX}/savings/monthly/stream"` |

## `main/api/forecast/forecast_router.py`

Forecast endpoints: the request body, one plain request and one live stream.

| Constant | Value |
| --- | --- |
| `FORECAST_MESSAGE` | `"Forecast generated."` |
| `FORECAST_CODE` | `"FORECAST_GENERATED"` |

| Class or function | Purpose |
| --- | --- |
| `class ForecastRequest` | The accepted body of a forecast request; unknown keys are refused. Fields: horizon_weeks, frequency, retail_charge_pct, model, ai_overview_enabled. |
| `_run_in_slot()` | Run the forecast while holding one of the server's run slots. |
| `_run(request, progress_handler)` | Hand the request's values to the forecast service. |
| `create_forecast(request)` | Answer one forecast request with the finished result. |
| `create_forecast_stream(request)` | Stream the forecast as server-sent events while it runs. |

## `main/api/savings/savings_router.py`

Savings (Lumpsum) endpoints: the request body, the available date range, the comparison, and its live stream.

| Constant | Value |
| --- | --- |
| `SAVINGS_MESSAGE` | `"Savings comparison generated."` |
| `SAVINGS_CODE` | `"SAVINGS_COMPARISON_GENERATED"` |

| Class or function | Purpose |
| --- | --- |
| `class SavingsRequest` | The accepted body of a lump-sum savings comparison request; unknown keys are refused. Fields: start_date, gold_grams, inr_savings_amount, annual_interest_rate_pct, compounding, retail_charge_pct, model, ai_overview_enabled. |
| `_run_in_slot()` | Run the lump-sum savings comparison while holding one of the server's run slots. |
| `_run(request, progress_handler)` | Hand the request's values to the lump-sum savings comparison service. |
| `read_savings_data_range()` | Return the first and last date a comparison can use. |
| `create_savings_comparison(request)` | Answer one lump-sum savings comparison request with the finished result. |
| `create_savings_comparison_stream(request)` | Stream the lump-sum savings comparison as server-sent events while it runs. |

## `main/api/savings_monthly/savings_monthly_router.py`

Savings (Monthly) endpoints: the request body, one plain request and one live stream.

| Constant | Value |
| --- | --- |
| `MONTHLY_MESSAGE` | `"Monthly savings comparison generated."` |
| `MONTHLY_CODE` | `"MONTHLY_SAVINGS_COMPARISON_GENERATED"` |

| Class or function | Purpose |
| --- | --- |
| `class MonthlySavingsRequest` | The accepted body of a monthly savings comparison request; unknown keys are refused. Fields: start_date, monthly_investment_inr, annual_interest_rate_pct, compounding, buy_rule, retail_charge_pct, model, ai_overview_enabled. |
| `_run_in_slot()` | Run the monthly savings comparison while holding one of the server's run slots. |
| `_run(request, progress_handler)` | Hand the request's values to the monthly savings comparison service. |
| `create_monthly_savings_comparison(request)` | Answer one monthly savings comparison request with the finished result. |
| `create_monthly_savings_comparison_stream(request)` | Stream the monthly savings comparison as server-sent events while it runs. |

## `main/api/shared/request_fields.py`

Request fields every feature shares, defined once.

| Class or function | Purpose |
| --- | --- |
| `retail_charge_field()` | Flat percentage added to INR prices for the retail view. |
| `ai_overview_enabled_field()` | False turns the AI Overview off: no model is checked or called. |
| `model_id_field()` | The AI model for the overview. None selects the server default. |

## `main/api/shared/run_event_stream.py`

Live delivery of a run as server-sent events, for every tab.

Events sent, in order:
  status    one per progress step: {type, message, timestamp}
  artifact  each file as soon as it is produced
  final     the standard success response holding the result, or
  error     the standard error response, if the run failed

The run happens in a worker thread; events are handed to the event loop
through a queue. Failures are described by the same function as every other
endpoint, so the stream never exposes internals.

| Constant | Value |
| --- | --- |
| `QUEUE_POLL_SECONDS` | `0.05` |

| Class or function | Purpose |
| --- | --- |
| `format_server_sent_event(event_name, data)` | Encode one event in the server-sent events wire format. |
| `format_progress_event(event)` | One status message, plus an artifact message when a file came with it. |
| `stream_run_events(run_function, success_message, success_code)` | Run in a worker thread and yield its progress, files and final answer. |
| `stream_run_events.handle_event(event)` | Pass a progress event from the worker thread to the event loop. |
| `class _RunStreamingResponse` | Frees the run slot if the stream is dropped before the run ever starts. |
| `_RunStreamingResponse.__init__(content, on_close)` | Remember what to call once the response is over. |
| `_RunStreamingResponse.__call__(scope, receive, send)` | Send the stream, then always run the closing step. |
| `build_event_stream_response(run_function, success_message, success_code)` | Take a run slot and build the streaming response; raises ServerBusyError when full. |
| `build_event_stream_response.run_and_release(progress_handler)` | Do the run and free its slot when the work ends. |
| `build_event_stream_response.events()` | Yield the stream's events and note that the run has started. |
| `build_event_stream_response.release_if_never_started()` | Free the slot of a stream that was dropped before starting. |

## `main/api/shared/system_router.py`

System endpoints: is the server up, and which AI models are installed locally.

| Class or function | Purpose |
| --- | --- |
| `health_check()` | Report that the server is up, for monitoring and container health checks. |
| `list_models()` | List the installed AI models and whether the AI Overview is enabled. |

## `main/api/trend/trend_router.py`

Trend analysis endpoints: the request body, one plain request and one live stream.

| Constant | Value |
| --- | --- |
| `TREND_MESSAGE` | `"Trend analysis generated."` |
| `TREND_CODE` | `"TREND_ANALYSIS_GENERATED"` |

| Class or function | Purpose |
| --- | --- |
| `class TrendRequest` | The accepted body of a trend analysis request; unknown keys are refused. Fields: period, start_date, end_date, spike_threshold_pct, fall_threshold_pct, selection, limit, model, ai_overview_enabled. |
| `_run_in_slot()` | Run the trend analysis while holding one of the server's run slots. |
| `_run(request, progress_handler)` | Hand the request's values to the trend analysis service. |
| `create_trend_analysis(request)` | Answer one trend analysis request with the finished result. |
| `create_trend_analysis_stream(request)` | Stream the trend analysis as server-sent events while it runs. |

## `main/api/validation/field_rules.py`

Checks for one request value each. Strict on purpose: "5" is not a number and
"yes" is not a boolean. A check returns None when the value is acceptable, else
what it should have been.

| Constant | Value |
| --- | --- |
| `_ISO_DATE` | `re.compile(r"\d{4}-\d{2}-\d{2}")` |

| Class or function | Purpose |
| --- | --- |
| `one_of(allowed)` | Build a check that accepts only the listed values. |
| `one_of.check(value)` | Return a complaint unless the value is one of the allowed ones. |
| `number(minimum, maximum, above_minimum)` | Build a check for a finite number within a range. |
| `number.check(value)` | Return a complaint unless the value is a number in range. |
| `whole_number(minimum, maximum)` | Build a check for an integer within a range. |
| `whole_number.check(value)` | Return a complaint unless the value is an integer in range. |
| `boolean(value)` | Return a complaint unless the value is true or false. |
| `iso_date(value)` | Return a complaint unless the value is a YYYY-MM-DD date. |
| `text_matching(pattern, maximum_length)` | Build a check for text of limited length matching a pattern. |
| `text_matching.check(value)` | Return a complaint unless the text is short enough and matches. |

## `main/api/validation/request_rules.py`

What every API request may contain: one table, one place.

A key that is not listed for its route is refused. A new endpoint must be added
here, or its requests are refused.

| Constant | Value |
| --- | --- |
| `_COMMON_FIELDS` | `{ "model": Field(rules.text_matching(MODEL_ID_PATTERN, 100), nullable=True), "ai_overview_enabled": Field(rule` |
| `_RETAIL_FIELDS` | `{ "retail_charge_pct": Field(rules.number(MINIMUM_RETAIL_CHARGE_PCT, MAXIMUM_RETAIL_CHARGE_PCT)), }` |
| `_DEPOSIT_FIELDS` | `{ "start_date": Field(rules.iso_date, nullable=True), "annual_interest_rate_pct": Field(rules.number(0, MAXIMU` |
| `_ANALYZE` | `RequestRules( {"period": Field(rules.one_of(SUPPORTED_HISTORY_PERIODS), required=True), **_RETAIL_FIELDS, **_C` |
| `_TREND` | `RequestRules( { "period": Field(rules.one_of(SUPPORTED_HISTORY_PERIODS), nullable=True), "start_date": Field(r` |
| `_FORECAST` | `RequestRules( { "horizon_weeks": Field(rules.whole_number(1, MAXIMUM_FORECAST_HORIZON_WEEKS)), "frequency": Fi` |
| `_SAVINGS` | `RequestRules( { "gold_grams": Field(rules.number(0, MAXIMUM_GOLD_GRAMS, above_minimum=True)), "inr_savings_amo` |
| `_SAVINGS_MONTHLY` | `RequestRules( { "monthly_investment_inr": Field( rules.number(0, MAXIMUM_MONTHLY_INVESTMENT_INR, above_minimum` |
| `_NOTHING` | `RequestRules({}, body_optional=True)` |

| Class or function | Purpose |
| --- | --- |
| `class Field` | One accepted body key: its check, and whether it is required or may be null. Fields: check, required, nullable. |
| `class RequestRules` | Everything one route accepts: its keys, whether the body may be empty, and checks across keys. Fields: fields, body_optional, cross_check. |
| `_check_trend_range(payload)` | Require either a period or a sensible date range for trend analysis. |

## `main/api/validation/request_validator.py`

The input validation layer. It runs before any endpoint code, for every API
route, and answers 400 for anything request_rules does not allow.

| Class or function | Purpose |
| --- | --- |
| `_refuse_constant(name)` | Reject NaN and Infinity, which standard JSON does not allow. |
| `_refuse_repeated_keys(pairs)` | Reject an object that names the same key twice. |
| `_read_body(body, rules)` | Parse the body into an object, or raise a validation error. |
| `validate_payload(payload, rules)` | Raise InputValidationError naming every problem, or return quietly. |
| `validate_request(request)` | Router dependency: refuse a bad request before anything processes it. |

## `main/app.py`

Application entry point.

Run from the Backend folder:

    python -m uvicorn main.app:app --reload

This module only wires things together: settings, logging, middleware,
exception handlers and routers. Behaviour lives in the layers it connects.

| Class or function | Purpose |
| --- | --- |
| `create_app(settings)` | Build the application: logging, limits, middleware, error handlers and routers. |
| `create_app.lifespan(application)` | Start the market data upkeep with the server and stop it on shutdown. |

## `main/core/config/settings.py`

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

| Constant | Value |
| --- | --- |
| `DEFAULT_PROJECT_NAME` | `"Gold Trends"` |
| `APPLICATION_DESCRIPTION` | `"Local gold price analysis API"` |
| `APPLICATION_VERSION` | `"1.0.0"` |
| `BACKEND_ROOT_DIRECTORY` | `Path(__file__).resolve().parents[3]` |
| `SYSTEM_LOG_FILE_NAME` | `"systemlog.txt"` |
| `VALID_LOG_LEVELS` | `("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")` |
| `DEFAULT_ALLOWED_CORS_ORIGINS` | `( "http://localhost:5173", "http://127.0.0.1:5173", )` |
| `DEFAULT_LOG_LEVEL` | `"INFO"` |
| `DEFAULT_LOG_FILE_MAXIMUM_BYTES` | `5 * 1024 * 1024` |
| `DEFAULT_LOG_FILE_BACKUP_COUNT` | `5` |
| `DEFAULT_RATE_LIMIT_RUNS_PER_MINUTE` | `30` |
| `DEFAULT_RATE_LIMIT_LOOKUPS_PER_MINUTE` | `120` |
| `DEFAULT_MAXIMUM_CONCURRENT_RUNS` | `4` |
| `DEFAULT_MODEL_TIMEOUT_SECONDS` | `300.0` |
| `DEFAULT_MODEL_CONTEXT_TOKENS` | `8192` |
| `DEFAULT_MODEL_MAX_OUTPUT_TOKENS` | `800` |
| `DEFAULT_MODEL_TEMPERATURE` | `0.2` |
| `DEFAULT_MODEL_KEEP_ALIVE` | `"30m"` |
| `DEFAULT_MARKET_ARTIFACT_MAX_AGE_SECONDS` | `24 * 60 * 60` |
| `DEFAULT_ARTIFACT_CLEANUP_INTERVAL_SECONDS` | `24 * 60 * 60` |
| `MAXIMUM_CLEANUP_INTERVAL_SECONDS` | `7 * 24 * 60 * 60` |
| `MAXIMUM_MODEL_TEMPERATURE` | `2.0` |
| `DEFAULT_TREND_SPIKE_PCT` | `3.0` |
| `DEFAULT_TREND_FALL_PCT` | `3.0` |
| `DEFAULT_TREND_ROLLING_WINDOW` | `3` |
| `DEFAULT_TREND_REVERSAL_RATIO` | `0.35` |
| `DEFAULT_TREND_RELEVANCE_THRESHOLD` | `0.50` |
| `DEFAULT_TREND_LIMIT` | `10` |
| `MAXIMUM_TREND_LIMIT` | `25` |
| `DEFAULT_NEWS_TIMEOUT_SECONDS` | `10.0` |
| `DEFAULT_BUYING_BEST_PCT` | `10.0` |
| `DEFAULT_BUYING_GOOD_PCT` | `3.0` |
| `DEFAULT_BUYING_BAD_PCT` | `3.0` |
| `DEFAULT_BUYING_TERRIBLE_PCT` | `10.0` |
| `ENV_FILE_PATH` | `"APP_ENV_FILE"` |
| `ENV_PROJECT_NAME` | `"APP_PROJECT_NAME"` |
| `ENV_DEFAULT_MODEL` | `"APP_DEFAULT_MODEL"` |
| `ENV_MODEL_TIMEOUT_SECONDS` | `"APP_MODEL_TIMEOUT_SECONDS"` |
| `ENV_MODEL_CONTEXT_TOKENS` | `"APP_MODEL_CONTEXT_TOKENS"` |
| `ENV_MODEL_MAX_OUTPUT_TOKENS` | `"APP_MODEL_MAX_OUTPUT_TOKENS"` |
| `ENV_MODEL_TEMPERATURE` | `"APP_MODEL_TEMPERATURE"` |
| `ENV_MODEL_KEEP_ALIVE` | `"APP_MODEL_KEEP_ALIVE"` |
| `ENV_LOG_DIRECTORY` | `"APP_LOG_DIRECTORY"` |
| `ENV_LOG_LEVEL` | `"APP_LOG_LEVEL"` |
| `ENV_LOG_MAX_BYTES` | `"APP_LOG_MAX_BYTES"` |
| `ENV_LOG_BACKUP_COUNT` | `"APP_LOG_BACKUP_COUNT"` |
| `ENV_CORS_ORIGINS` | `"APP_CORS_ORIGINS"` |
| `ENV_AI_OVERVIEW_ENABLED` | `"APP_AI_OVERVIEW_ENABLED"` |
| `ENV_API_DOCS_ENABLED` | `"APP_API_DOCS_ENABLED"` |
| `ENV_RATE_LIMIT_RUNS_PER_MINUTE` | `"APP_RATE_LIMIT_RUNS_PER_MINUTE"` |
| `ENV_RATE_LIMIT_LOOKUPS_PER_MINUTE` | `"APP_RATE_LIMIT_LOOKUPS_PER_MINUTE"` |
| `ENV_MAXIMUM_CONCURRENT_RUNS` | `"APP_MAX_CONCURRENT_RUNS"` |
| `ENV_MARKET_ARTIFACT_MAX_AGE_SECONDS` | `"APP_MARKET_ARTIFACT_MAX_AGE_SECONDS"` |
| `ENV_ARTIFACT_CLEANUP_INTERVAL_SECONDS` | `"APP_ARTIFACT_CLEANUP_INTERVAL_SECONDS"` |
| `ENV_ARTIFACTS_DIRECTORY` | `"APP_ARTIFACTS_DIRECTORY"` |
| `ENV_MARKET_WARMUP_ENABLED` | `"APP_MARKET_WARMUP_ENABLED"` |
| `ENV_TREND_SPIKE_PCT` | `"APP_TREND_DEFAULT_SPIKE_PCT"` |
| `ENV_TREND_FALL_PCT` | `"APP_TREND_DEFAULT_FALL_PCT"` |
| `ENV_TREND_ROLLING_WINDOW` | `"APP_TREND_ROLLING_WINDOW"` |
| `ENV_TREND_REVERSAL_RATIO` | `"APP_TREND_REVERSAL_RATIO"` |
| `ENV_TREND_RELEVANCE_THRESHOLD` | `"APP_TREND_RELEVANCE_THRESHOLD"` |
| `ENV_TREND_LIMIT` | `"APP_TREND_DEFAULT_LIMIT"` |
| `ENV_NEWS_TIMEOUT_SECONDS` | `"APP_NEWS_TIMEOUT_SECONDS"` |
| `ENV_BUYING_BEST_PCT` | `"APP_BUYING_SIGNAL_BEST_PCT"` |
| `ENV_BUYING_GOOD_PCT` | `"APP_BUYING_SIGNAL_GOOD_PCT"` |
| `ENV_BUYING_BAD_PCT` | `"APP_BUYING_SIGNAL_BAD_PCT"` |
| `ENV_BUYING_TERRIBLE_PCT` | `"APP_BUYING_SIGNAL_TERRIBLE_PCT"` |
| `_KEY_PATTERN` | `re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")` |
| `_INLINE_COMMENT_PATTERN` | `re.compile(r"\s+#.*$")` |
| `DEFAULT_BUYING_BENCHMARKS` | `BuyingBenchmarks( best_pct=DEFAULT_BUYING_BEST_PCT, good_pct=DEFAULT_BUYING_GOOD_PCT, bad_pct=DEFAULT_BUYING_B` |

| Class or function | Purpose |
| --- | --- |
| `class BuyingBenchmarks` | Percent distance of today's price from an earlier average, per label. Best at least best_pct cheaper than the average Good at least good_pct cheaper (and not Best) Okay anything between Good and Bad Bad at least bad_pct pricier Terrible at least terrible_pct pricier Fields: best_pct, good_pct, bad_pct, terrible_pct. |
| `BuyingBenchmarks.to_dict()` | The benchmarks as plain data for responses. |
| `are_benchmarks_consistent(benchmarks)` | All positive, and the milder label never needs more than the stronger one. |
| `class Settings` | Every tunable value, read once at startup and never changed afterwards. Fields: project_name, application_description, application_version, allowed_cors_origins, log_directory, system_log_file_name, log_level, log_file_maximum_bytes, log_file_backup_count, ai_overview_enabled, api_docs_enabled, rate_limit_runs_per_minute, rate_limit_lookups_per_minute, maximum_concurrent_runs, configured_default_model_id, model_timeout_seconds, model_context_tokens, model_max_output_tokens, model_temperature, model_keep_alive, artifacts_directory, market_artifact_max_age_seconds, artifact_cleanup_interval_seconds, market_warmup_enabled, buying_benchmarks, trend_default_spike_pct, trend_default_fall_pct, trend_rolling_window, trend_reversal_ratio, trend_relevance_threshold, trend_default_limit, news_timeout_seconds, env_file_path. |
| `Settings.application_title()` | The API's display name. |
| `Settings.system_log_path()` | Where the system log file is written. |
| `_parse_env_value(raw_value)` | Strip quotes or a trailing comment from one env file value. |
| `parse_env_file_text(file_text)` | The NAME=value pairs of an env file's text. Malformed lines are skipped. |
| `apply_env_file(env_file_path, environment)` | Put the file's values into the environment, never replacing a variable that is already set. Returns the names that were applied. |
| `_resolve_env_file_path()` | Pick the env file: APP_ENV_FILE, else Backend/.env. |
| `_read_positive_number(variable_name, default_value, as_integer)` | Read a number above zero, falling back to the default. |
| `_read_count(variable_name, default_value)` | A whole number of at least 1. |
| `_read_temperature()` | Read the model temperature within its allowed range. |
| `_read_keep_alive()` | Read how long Ollama keeps a model loaded. |
| `_read_log_level()` | Read the log level, accepting only known names. |
| `_read_cors_origins()` | Read the allowed web origins, refusing the wildcard. |
| `_read_log_directory()` | Read the log folder, defaulting to Backend/logs. |
| `_read_artifacts_directory()` | Read the saved data folder, defaulting to Backend/artifacts. |
| `_read_switch(variable_name, default_value)` | Read a true or false setting. |
| `_read_kill_switch(variable_name)` | On when unset; otherwise only a clear yes keeps it on, so a typo switches it off. |
| `_read_project_name()` | Read the project name shown in titles and reports. |
| `_read_buying_benchmarks()` | Read the buying signal percentages, using defaults if inconsistent. |
| `load_settings()` | Load the env file and build the settings from the environment. |
| `get_settings()` | The process-wide settings. Read once; call reset_settings_cache in tests. |
| `reset_settings_cache()` | Forget the loaded settings so they are read again (used by tests). |

## `main/core/errors/application_errors.py`

Every expected failure the application can report.

All of them derive from ApplicationError, so one global handler can turn
any of them into the standard error response. Each carries:

* a safe, human-readable message (never a stack trace),
* a stable machine-readable error code,
* the HTTP status code to answer with,
* run_metadata: the files produced before the failure, so the screen can
  still offer the intermediate data.

Anything that is NOT an ApplicationError is an unexpected bug. It is logged
with its stack trace and answered with a generic message.

| Class or function | Purpose |
| --- | --- |
| `class ApplicationError` | Base class for every expected failure. |
| `ApplicationError.__init__(message, http_status_code, error_code, field)` | Keep the safe message, status, code and field of the failure. |
| `class InputValidationError` | A request value is outside what the application accepts. |
| `class MarketDataUnavailableError` | Market data could not be downloaded and no saved copy exists. |
| `class DataProcessingError` | Downloaded data could not be converted or analysed. |
| `class AnalysisError` | The Price analysis run could not be completed. |
| `class TrendAnalysisError` | The Trend analysis run could not be completed. |
| `class ForecastError` | The forecast could not be completed. |
| `class SavingsError` | A savings comparison (lumpsum or monthly) could not be completed. |
| `class ModelPipelineError` | Base class for every expected language-model failure. |
| `class UnknownModelError` | The requested model is invalid, not installed, or cannot chat. |
| `class ModelProviderUnavailableError` | The model provider could not be reached (Ollama is stopped). |
| `class InvalidModelResponseError` | The provider answered, but the answer is unusable. |
| `class ServerBusyError` | Every run slot is taken; the caller should retry shortly. |

## `main/core/errors/exception_handlers.py`

The single place where failures become responses.

Handlers are registered once on the application. Endpoints and services just
raise; they never build error responses themselves.

* ApplicationError         -> its own status code, message and error code
* RequestValidationError   -> 400 listing every invalid field
* HTTP errors (404, 405..) -> the same envelope
* anything else            -> 500 with a generic message and a request id.
                              The real exception and stack trace go to the
                              system log only.

| Constant | Value |
| --- | --- |
| `INTERNAL_ERROR_CODE` | `"INTERNAL_SERVER_ERROR"` |
| `VALIDATION_ERROR_CODE` | `"REQUEST_VALIDATION_FAILED"` |
| `_HTTP_ERROR_CODES` | `{ 404: ("NOT_FOUND", "The requested address does not exist."), 405: ("METHOD_NOT_ALLOWED", "That method is not` |

| Class or function | Purpose |
| --- | --- |
| `build_unexpected_error_message()` | The message for a bug, pointing the caller at the request id. |
| `describe_exception(exc)` | Status code and response body for any exception, and the log entry for it. Used by the HTTP handlers below and by the analysis event stream, so a failure looks the same however it reaches the caller. |
| `_validation_error_details(exc)` | Turn FastAPI's validation errors into the standard error list. |
| `handle_application_error(request, exc)` | Answer an expected failure with its own status and message. |
| `handle_request_validation_error(request, exc)` | Answer a malformed request with 400 and the problems found. |
| `handle_http_exception(request, exc)` | Answer errors such as 404 and 405 in the standard shape. |
| `handle_unexpected_exception(request, exc)` | Answer a bug with a generic 500, logging the details. |
| `register_exception_handlers(application)` | Attach every handler to the application. |

## `main/core/llm/ai_overview_service.py`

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

| Constant | Value |
| --- | --- |
| `OVERVIEW_STATUS_GENERATED` | `"generated"` |
| `OVERVIEW_STATUS_UNAVAILABLE` | `"unavailable"` |
| `OVERVIEW_STATUS_FAILED` | `"failed"` |
| `OVERVIEW_STATUS_SKIPPED` | `"skipped"` |
| `SKIPPED_OVERVIEW_MESSAGE` | `"The AI Overview is turned off."` |
| `FAILED_OVERVIEW_MESSAGE` | `"The AI Overview could not be written. {detail}"` |
| `UNEXPECTED_FAILURE_DETAIL` | `"An unexpected problem occurred."` |
| `PROMPT_TOKEN_BUDGET` | `4000` |
| `ADMIN_DISABLED_CODE` | `"ADMIN_DISABLED"` |
| `ADMIN_DISABLED_MESSAGE` | `"The AI Overview is disabled by the administrator."` |

| Class or function | Purpose |
| --- | --- |
| `class AiOverview` | The outcome of one overview attempt: the text per view, or why there is none. Fields: status, model_id, provider, views, message, reason_code, duration_seconds, figures_checked, unverified_figures. |
| `AiOverview.is_generated()` | Whether text was actually written. |
| `AiOverview.to_dict()` | The outcome as it appears in responses. |
| `_log_prompt_size(subject, combined_prompt)` | Log the estimated prompt size and warn when it is large. |
| `_write_view_texts(pipeline, subject, report_progress)` | Ask the model for all views at once, or one by one if that fails. |
| `_check_figures(subject, view_texts, facts_by_view)` | List figures in the written text that the statistics do not support. |
| `generate_ai_overview(subject, facts_by_view, requested_model_id, report_progress, enabled)` | Check the model, write the overview. Never raises. facts_by_view is used only to verify the written figures afterwards; the model is sent subject.statistics_prompt. With enabled=False nothing about the model is checked or called. |
| `generate_ai_overview.report(event_type, message)` | Send a progress message without letting a listener break the run. |

## `main/core/llm/llm_gateway.py`

The single door to the language model.

Every part of the application that needs a model goes through here:

* check_llm_availability: is a usable model reachable right now? Never
  raises; the answer says why when it is not.
* generate_model_text: send one conversation and get the text back. Logs the
  model, the purpose, the prompt size and the time taken, so every model
  call can be found in the system log.

Nothing else imports the provider pipelines for generation.

| Constant | Value |
| --- | --- |
| `UNEXPECTED_AVAILABILITY_MESSAGE` | `"The AI model could not be reached because of an unexpected problem."` |

| Class or function | Purpose |
| --- | --- |
| `class LlmAvailability` | Whether a model can be used, and the safe reason when it cannot. Fields: is_available, pipeline, reason_code, reason. |
| `check_llm_availability(requested_model_id)` | Resolve the model. Never raises: an unusable model is an answer. |
| `generate_model_text(pipeline, messages, purpose)` | One model call. Raises ModelPipelineError subclasses on failure. |

## `main/core/llm/model_pipelines.py`

Model pipelines: the provider-neutral contract, the Ollama implementation,
and model discovery.

The application never talks to a model provider directly. It talks to a
ModelPipeline, and each pipeline owns everything provider specific: the
client, error translation, and cleaning of the returned text. The model has
one job in this application: write text from statistics that were already
calculated. It is never asked to fetch data, call tools, or do arithmetic.

Conversation format (shared by every pipeline): messages are plain
dictionaries, {"role": "system" | "user", "content": str}.

Ollama is the only provider today. To add another one, implement a
ModelPipeline for it, list its models in list_available_models, and return
its pipeline from resolve_pipeline. Model ids will then need a provider
prefix, because Ollama ids such as "qwen2.5:1.5b" are not namespaced.

| Constant | Value |
| --- | --- |
| `OLLAMA_PROVIDER` | `"ollama"` |
| `_REASONING_BLOCK_PATTERN` | `re.compile( r"<think>.*?</think>", flags=re.DOTALL \| re.IGNORECASE )` |
| `FALLBACK_DEFAULT_MODEL_ID` | `"qwen2.5:1.5b"` |
| `MODEL_ID_PATTERN` | `re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@-]{0,99}$")` |
| `CAPABILITY_TEXT_GENERATION` | `"completion"` |

| Class or function | Purpose |
| --- | --- |
| `class AvailableModel` | One selectable model, as shown in the UI model picker. Fields: model_id, provider, display_name, parameter_size, family, quantization, size_bytes. |
| `AvailableModel.to_dict()` | The model as plain data for the model list. |
| `class ProviderStatus` | Whether a model provider could be reached, and what to tell the user. Fields: provider, is_reachable, message. |
| `ProviderStatus.to_dict()` | The status as plain data. |
| `class ModelCatalog` | The answer to the model list request: models, default, provider state and the kill switch. Fields: models, default_model_id, provider_statuses, warnings, ai_overview_enabled. |
| `ModelCatalog.to_dict()` | The catalog as plain data. |
| `class ModelPipeline` | One model behind one provider, with its own request handling. |
| `ModelPipeline.__init__(descriptor)` | Keep the description of the model this pipeline serves. |
| `ModelPipeline.model_id()` | The model's name. |
| `ModelPipeline.provider()` | The provider's name. |
| `ModelPipeline.generate_text(messages)` | Return the model's plain-text answer, cleaned and non-empty. |
| `strip_reasoning_blocks(model_text)` | Remove the thinking sections that reasoning models include. |
| `class OllamaPipeline` | The Ollama implementation: sends the chat, translates errors and cleans the answer. |
| `OllamaPipeline.__init__(descriptor, client)` | Keep the model description and the Ollama client. |
| `OllamaPipeline._chat(messages, options, keep_alive)` | Send one chat request and turn client errors into application errors. |
| `OllamaPipeline.generate_text(messages)` | Return the model's cleaned, non-empty answer. |
| `get_default_model_id()` | The configured default model, or the built-in fallback. |
| `build_ollama_client()` | The host comes from OLLAMA_HOST, the library's own setting. |
| `describe_ollama_model(model_id, show_response, size_bytes)` | Return None for models that cannot generate text (embedders). |
| `_build_unreachable_catalog(default_model_id, message)` | The model list to return when Ollama cannot be used. |
| `list_available_models()` | List installed models. Never raises when Ollama is down. |
| `resolve_pipeline(model_id)` | Build the pipeline for one model. Raises UnknownModelError for an invalid, missing, or non-chat model and ModelProviderUnavailableError when Ollama cannot be reached. |

## `main/core/llm/overview_prompts.py`

Prompts for the AI Overview: the template engine and the shared rules.

The statistics handed to the model are final: Python already calculated,
rounded and labelled every number. Each tab fills its own prompt template
with those numbers, so the model reads a written briefing, not a table of
keys. This module holds the engine that fills a template, and what is common
to every tab: the system rules, the required answer format, and a size
estimate. Small models follow a short, rigid instruction better than a long
one, so the rules are few and explicit.

Prompt templates
----------------
A template is a plain text file written as the briefing a person would give a
colleague, with the numbers left as placeholders:

    The latest price is {original.latest_price|rupees} per gram.

so the model reads "The latest price is 5,123.46 rupees per gram." instead of
a key and a number. Syntax:

    {path.to.value}            a value from the statistics, as plain text
    {path.to.value|format}     the value formatted (see FORMATTERS)
    [[ sentence with {x} ]]    optional: the whole sentence is dropped when
                               any value inside it is missing (None)
    {{each path.to.list}} ... {{end}}
                               repeats the text for every item of a list;
                               inside, {item.name} is a value of that item

A value that is missing outside an optional sentence reads "not available".
A path that does not exist at all is a mistake in the template, so it raises
PromptTemplateError (the tests catch it before it ships). A path that runs
into a missing parent (None) is simply a missing value.

Templates live next to the feature that fills them, in prompt_templates/.

| Constant | Value |
| --- | --- |
| `NOT_AVAILABLE_TEXT` | `"not available"` |
| `_PLACEHOLDER_PATTERN` | `re.compile(r"\{([A-Za-z_][\w.]*)(?:\\|([a-z_]+))?\}")` |
| `_OPTIONAL_PATTERN` | `re.compile(r"\[\[(.*?)\]\]", re.DOTALL)` |
| `_EACH_PATTERN` | `re.compile(r"\{\{each ([A-Za-z_][\w.]*)\}\}(.*?)\{\{end\}\}", re.DOTALL)` |
| `_BLANK_LINES_PATTERN` | `re.compile(r"\n{3,}")` |
| `_SPACES_BEFORE_NEWLINE_PATTERN` | `re.compile(r"[ \t]+\n")` |
| `_DOUBLE_SPACE_PATTERN` | `re.compile(r"(?<=\S) {2,}")` |
| `ITEM_NAME` | `"item"` |
| `SYSTEM_PROMPT_TEMPLATE` | `""" You are the {project_name} assistant, a plain-language writer for gold price statistics. All numbers you r` |
| `CHARACTERS_PER_TOKEN` | `3.0` |

| Class or function | Purpose |
| --- | --- |
| `class PromptTemplateError` | The template refers to something that does not exist or is malformed. |
| `_trim_number(value, decimals)` | Format a number without needless trailing zeros. |
| `_format_date(value)` | Write an ISO date the way a person would. |
| `_require_number(value)` | Return the value as a number, or fail the template. |
| `load_prompt_template(template_path)` | Read a feature's prompt template file. |
| `_lookup(context, dotted_path)` | Find a value by its dotted path in the facts. |
| `_render_placeholders(text, context)` | Optional sentences first, then every remaining placeholder. |
| `_render_placeholders.render_optional(match)` | Fill an optional block, or drop it when a value is missing. |
| `_render_placeholders.render_placeholder(match)` | Fill one placeholder with its formatted value. |
| `_render_each_block(match, context)` | Repeat a block once for each item of a list. |
| `_tidy(text)` | Remove the gaps left where optional sentences were dropped. |
| `render_prompt_template(template_text, context)` | Fill a template with the finished statistics. |
| `class OverviewSubject` | What one tab's overview is about: its filled prompt and its views. Fields: feature_name, view_names, statistics_prompt. |
| `estimate_token_count(text)` | A cautious estimate, good enough to keep a prompt inside a context window. |
| `build_system_prompt()` | The fixed instructions that keep the model to summarizing. |
| `build_system_message()` | The instructions as a chat message. |
| `build_combined_prompt(subject)` | The briefing, then a request for every view under its own marker line. |
| `build_single_view_prompt(subject, view_name)` | Fallback prompt for one view, used when the combined answer is unusable. |

## `main/core/llm/overview_text.py`

Reading the model's answer: cleaning it, splitting it into views, and
checking the figures.

The model is asked for sections introduced by marker lines such as
[ORIGINAL] and [RETAIL]. Small models do not always obey, so the parser is
lenient about decoration (markdown bold, headings, colons) and returns None
when any section is missing; the caller then asks for each view separately.

Small models also answer in markdown (**bold**, ### headings, bullet lists)
even when told not to, so each section is stripped down to plain paragraphs.

The model is told to copy numbers, never to calculate them. The grounding
check verifies that: every figure written in the overview must match a figure
in the statistics it was given (allowing for rounding and for a sign dropped
by words such as "fell" or "down"). Figures that match nothing are returned so
they can be logged, which makes a made-up number visible instead of silently
trusted.

| Constant | Value |
| --- | --- |
| `_DECORATION_PATTERN` | `re.compile(r"[\s#*_>\-:\[\]()`]+")` |
| `_HEADER_WORDS` | `{"price", "prices", "view", "section", "rate", "rates"}` |
| `MAXIMUM_MARKER_WORDS` | `3` |
| `_NUMBER_PATTERN` | `re.compile(r"\d[\d,]*(?:\.\d+)?")` |
| `RELATIVE_TOLERANCE` | `0.006` |
| `ABSOLUTE_TOLERANCE` | `0.011` |
| `MAXIMUM_REPORTED_FIGURES` | `20` |
| `_CODE_FENCE_LINE_PATTERN` | `re.compile(r"^\s*(```\|~~~)")` |
| `_HEADING_LINE_PATTERN` | `re.compile(r"^\s{0,3}#{1,6}(\s\|$)")` |
| `_STANDALONE_EMPHASIS_LINE_PATTERN` | `re.compile(r"^\s*(\*\*\|__)[^*_\n]+(\*\*\|__)\s*:?\s*$")` |
| `_HORIZONTAL_RULE_PATTERN` | `re.compile(r"^\s*([-*_=]\s*){3,}$")` |
| `_TABLE_SEPARATOR_PATTERN` | `re.compile(r"^\s*\\|?(\s*:?-{2,}:?\s*\\|)+\s*:?-*:?\s*\\|?\s*$")` |
| `_BLOCKQUOTE_PATTERN` | `re.compile(r"^\s{0,3}>+\s?")` |
| `_BULLET_PATTERN` | `re.compile(r"^\s*[-*+\u2022\u25aa\u25cf\u25e6\u2023]\s+")` |
| `_NUMBERED_ITEM_PATTERN` | `re.compile(r"^\s*\d{1,2}[.)]\s+")` |
| `_IMAGE_PATTERN` | `re.compile(r"!\[([^\]]*)\]\([^)]*\)")` |
| `_LINK_PATTERN` | `re.compile(r"\[([^\]]+)\]\([^)]*\)")` |
| `_INLINE_CODE_PATTERN` | `re.compile(r"`([^`]*)`")` |
| `_STRONG_PATTERN` | `re.compile(r"(\*\*\|__)(?=\S)(.+?)(?<=\S)\1", re.DOTALL)` |
| `_EMPHASIS_STAR_PATTERN` | `re.compile(r"(?<![\w*])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])")` |
| `_EMPHASIS_UNDERSCORE_PATTERN` | `re.compile(r"(?<![\w_])_(?=[^\s_])(.+?)(?<=[^\s_])_(?![\w_])")` |
| `_STRAY_MARKER_PATTERN` | `re.compile(r"\*{2,}\|_{2,}")` |
| `_DECORATIVE_SYMBOL_PATTERN` | `re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")` |
| `_SPACE_RUN_PATTERN` | `re.compile(r"[ \t]{2,}")` |
| `SENTENCE_END_CHARACTERS` | `".!?:;"` |

| Class or function | Purpose |
| --- | --- |
| `_marker_view_name(line, view_names)` | Return the view name if the line is a section marker. |
| `parse_sectioned_answer(model_text, view_names)` | Split the answer by marker lines. None if any section is missing or empty. |
| `extract_figures(text)` | Every number in the text, as written and as a value. |
| `collect_fact_values(facts)` | Every number in the statistics, including those inside date strings. |
| `collect_fact_values.visit(item)` | Gather every number found in a nested value. |
| `_matches_any_fact(figure_value, fact_values)` | Whether a written figure is one of the facts, allowing for rounding. |
| `find_unverified_figures(overview_text, facts)` | The figures in the text that match no statistic, and how many figures were checked in total. |
| `_strip_inline_styling(text)` | Remove markdown emphasis and links from a line. |
| `_convert_table_row(line)` | Turn a markdown table row into plain text. |
| `clean_overview_text(model_text)` | Plain paragraphs from a model answer: no headings, bold or italics, code marks, links, tables, quotes, bullets or emoji. List items become sentences, headings and label-only lines are dropped, and the lines of a paragraph are joined into one. A blank line still separates paragraphs. |
| `clean_overview_text.start_new_paragraph()` | Close the current paragraph. |

## `main/core/logging/request_logging_middleware.py`

Request logging middleware, and the redaction it uses.

For every HTTP request it:

1. gives the request an id (a well-formed X-Request-ID from the caller is
   kept) and returns it in the X-Request-ID response header,
2. reads the body, refuses bodies above the configured limit with 413, and
   writes the INPUT line (method, path, query, sanitized body) to the system
   log before any work starts, so even invalid inputs are on record,
3. adds basic security headers to every response,
4. writes the RESPONSE line with status and duration,
5. answers a bug nobody handled with the standard 500 response, so the
   caller always receives the response format and the request id.

Inputs are logged so that any result can be traced back to what was asked.
The caller's IP address is never logged.
Secrets must never reach a log file, long values must not flood it, and the
result must stay valid JSON-like data, which is what sanitize_for_logging is
for.

It is a plain ASGI middleware, so streaming responses are not buffered.

| Constant | Value |
| --- | --- |
| `REDACTED_TEXT` | `"***redacted***"` |
| `SENSITIVE_KEY_FRAGMENTS` | `( "password", "passwd", "secret", "token", "authorization", "api_key", "apikey", "cookie", "credential", )` |
| `MAXIMUM_STRING_CHARACTERS` | `500` |
| `MAXIMUM_LIST_ITEMS` | `50` |
| `MAXIMUM_DEPTH` | `6` |
| `MAXIMUM_REQUEST_BODY_BYTES` | `4096` |
| `REQUEST_ID_HEADER_NAME` | `"x-request-id"` |
| `SECURITY_HEADERS` | `{ "x-content-type-options": "nosniff", "x-frame-options": "DENY", "referrer-policy": "no-referrer", }` |
| `NO_INPUT_TEXT` | `"-"` |

| Class or function | Purpose |
| --- | --- |
| `is_sensitive_key(key_name)` | Whether a key's name suggests a secret. |
| `sanitize_for_logging(value, depth)` | Redact secrets and shorten anything large. Never raises. |
| `format_for_logging(value)` | Compact single-line text of the sanitized value. |
| `class RequestBodyTooLargeError` | The body exceeded the configured limit while it was being read. |
| `class RequestLoggingMiddleware` | Logs each request and response, assigns the request id, limits the body size and adds security headers. |
| `RequestLoggingMiddleware.__init__(app, maximum_request_body_bytes)` | Keep the application and the body size limit. |
| `RequestLoggingMiddleware.__call__(scope, receive, send)` | Handle one request from input log to response log. |
| `RequestLoggingMiddleware.__call__.send_with_headers(message)` | Add the request id and security headers to the response. |
| `RequestLoggingMiddleware._read_body(receive)` | Read the whole body, stopping once it is too large. |
| `RequestLoggingMiddleware._replay_body(body_bytes, original_receive)` | Hands the already-read body to the application, once. Later calls go to the real receive channel: streaming responses use it to notice that the client disconnected, so answering "disconnected" ourselves would cut every stream short. |
| `RequestLoggingMiddleware._replay_body.replay()` | Give the already read body to the application, then defer to the connection. |
| `RequestLoggingMiddleware._describe_inputs(content_type, query_string, body_bytes)` | Build the sanitized text of the query and body for the log. |

## `main/core/logging/system_logging.py`

System log, and the id of the request being served.

The system log is the operational record of the server. Everything under the
"app" logger name is written to systemlog.txt (and to the console). The file
rotates by size and keeps a fixed number of old files, so it can never fill
the disk. Every line carries the request id, so all lines of one request can
be found with a single search. The log holds startup, warnings, failures,
timings, and the inputs of every request.

The request id lives in a context variable, so it is available anywhere
without being passed around: the request logging middleware sets it, and the
log formatter and the response builders read it.

| Constant | Value |
| --- | --- |
| `NO_REQUEST_ID` | `"-"` |
| `_ACCEPTED_REQUEST_ID_PATTERN` | `re.compile(r"^[A-Za-z0-9._-]{8,64}$")` |
| `ROOT_LOGGER_NAME` | `"app"` |
| `LOG_LINE_FORMAT` | `"%(asctime)s \| %(levelname)-8s \| %(name)s \| req=%(request_id)s \| %(message)s"` |
| `_FILE_HANDLER_MARKER` | `"_app_system_file_handler"` |
| `_CONSOLE_HANDLER_MARKER` | `"_app_console_handler"` |

| Class or function | Purpose |
| --- | --- |
| `generate_request_id()` | Make a new request id. |
| `choose_request_id(caller_supplied_request_id)` | Keep a well-formed id from the caller, otherwise make a new one. |
| `get_current_request_id()` | The id of the request being served. |
| `set_current_request_id(request_id)` | Bind an id to the current request. |
| `reset_current_request_id(token)` | Restore the id that was bound before. |
| `class RequestIdFilter` | Adds the current request id to every log record. |
| `RequestIdFilter.filter(record)` | Stamp the record with the request id. |
| `_remove_app_handlers(root_logger)` | Detach and close the handlers this module added. |
| `configure_system_logging(settings)` | Attach the rotating file handler and the console handler. Safe to call more than once: earlier handlers are replaced, not duplicated. Returns the log file path, or None when the file could not be opened (logging then continues on the console only, because a read-only disk must not stop the server). |
| `shutdown_system_logging()` | Close the log handlers. |

## `main/core/responses/api_response.py`

The one response format every endpoint uses, success or failure.

    {
      "success": true,
      "responseDetails": {
        "message": "Forecast generated.",
        "code": "FORECAST_GENERATED",
        "requestId": "9f2c...",
        "timestamp": "2026-11-22T10:15:30+00:00"
      },
      "otherData": { ...the feature's payload... },
      "errors": []
    }

On failure "success" is false, "errors" lists code, message and (when one
input is to blame) field, and "otherData" holds only what is still useful,
for example the metadata of files produced before the failure.

The frontend reads this shape in exactly one place (api/httpClient.ts).

| Constant | Value |
| --- | --- |
| `RESPONSE_CODE_SUCCESS` | `"SUCCESS"` |

| Class or function | Purpose |
| --- | --- |
| `class ErrorDetail` | One problem in an error response: a code, a message and the field it concerns. Fields: code, message, field. |
| `ErrorDetail.to_dict()` | The problem as plain data. |
| `empty_run_metadata()` | Metadata for a failure that produced no files. |
| `_build_response_details(message, code)` | The message, code, time and request id of every response. |
| `build_success_response(message, other_data, code)` | The standard success body. |
| `build_error_response(message, code, errors, other_data)` | The standard error body. |
| `build_success_json_response(message, other_data, code, status_code)` | The success body as an HTTP response. |
| `build_error_json_response(status_code, message, code, errors, other_data)` | The error body as an HTTP response. |

## `main/core/security/rate_limit_middleware.py`

Per-caller request rate limiting, answering HTTP 429 when a limit is passed.

Each caller has two one-minute sliding windows: one for runs (POST requests,
which do the heavy work) and one for lookups (everything else). Counts live in
memory only, so they reset on restart and are not shared between processes.

The caller is the address of the connection.

| Constant | Value |
| --- | --- |
| `WINDOW_SECONDS` | `60.0` |
| `MAXIMUM_TRACKED_CALLERS` | `10_000` |
| `RATE_LIMITED_CODE` | `"RATE_LIMITED"` |

| Class or function | Purpose |
| --- | --- |
| `class RateLimitMiddleware` | Plain ASGI middleware, so streaming responses are not buffered. |
| `RateLimitMiddleware.__init__(app, runs_per_minute, lookups_per_minute)` | Keep the limits and start with no history. |
| `RateLimitMiddleware.__call__(scope, receive, send)` | Pass the request on, or answer 429 with a Retry-After header. |
| `RateLimitMiddleware._identify_caller(scope)` | The address the request came from. |
| `RateLimitMiddleware._register_request(caller, is_run)` | Count the request. Returns the seconds to wait when it is over the limit. |

## `main/core/security/run_slots.py`

A cap on how many analysis runs may work at the same time, across all callers.

| Class or function | Purpose |
| --- | --- |
| `configure_run_slots(maximum_runs)` | Set the cap and forget earlier runs. Called when the application is built. |
| `acquire_run_slot()` | Take a slot and return the function that frees it. Raises ServerBusyError when full. |
| `acquire_run_slot.release()` | Free the slot; calling it again does nothing. |

## `main/services/analysis/analysis_artifacts.py`

Artifacts specific to the Price analysis: retail datasets and report.

| Constant | Value |
| --- | --- |
| `FILENAME_GOLD_INR_PER_OUNCE_RETAIL` | `"gold_inr_per_ounce_retail.csv"` |
| `FILENAME_GOLD_INR_PER_GRAM_RETAIL` | `"gold_inr_per_gram_retail.csv"` |
| `FILENAME_ANALYSIS_REPORT` | `"analysis.txt"` |

| Class or function | Purpose |
| --- | --- |
| `build_gold_inr_per_ounce_retail_artifact(retail_data, retail_charge_pct)` | The retail INR per ounce prices as CSV. |
| `build_gold_inr_per_gram_retail_artifact(retail_data, retail_charge_pct)` | The retail INR per gram prices as CSV. |
| `build_analysis_report_artifact(run_id, run_started_at, request_parameters, analysis, dataset_metadata, retail_charge_pct, retail_analysis, retail_dataset_metadata, ai_overview, buying_signal)` | The text report of a price analysis run. |

## `main/services/analysis/analysis_buying_signal.py`

Buying signal: is today's gold price a good one to buy at?

Today's price is compared with the average price over earlier windows (the
previous week, two weeks, month ... up to everything downloaded) and each
comparison gets a plain label: Best, Good, Okay, Bad or Terrible.

    difference = (today's price - average) / average

A negative difference means gold is cheaper than usual for that window. The
label comes from benchmarks, percentages the user can change:

    Best      at least best_pct cheaper than the average
    Good      at least good_pct cheaper (and not Best)
    Okay      anything in between
    Bad       at least bad_pct pricier
    Terrible  at least terrible_pct pricier

The default benchmarks come from the env file (APP_BUYING_SIGNAL_*). The
backend labels every window with them and returns the differences, so the
browser can relabel the same results with the user's own benchmarks without
asking again. This is a descriptive comparison with past prices, not a
prediction or advice.

| Constant | Value |
| --- | --- |
| `RATING_BEST` | `"Best"` |
| `RATING_GOOD` | `"Good"` |
| `RATING_OKAY` | `"Okay"` |
| `RATING_BAD` | `"Bad"` |
| `RATING_TERRIBLE` | `"Terrible"` |
| `RATING_SCALE` | `(RATING_BEST, RATING_GOOD, RATING_OKAY, RATING_BAD, RATING_TERRIBLE)` |
| `COVERAGE_TOLERANCE_DAYS` | `7` |
| `COVERAGE_TOLERANCE_SHARE_OF_WINDOW` | `0.25` |
| `MINIMUM_PRIOR_OBSERVATIONS` | `2` |
| `BENCHMARK_TOLERANCE_PCT` | `1e-9` |
| `LEVEL_DIFFERENCE_PCT` | `0.05` |
| `MAX_WINDOW_KEY` | `"MAX"` |
| `GRAM_PRICE_KEY` | `"gold_inr_per_gram"` |
| `COMPARISON_WINDOWS` | `( ComparisonWindow("1W", "1 week", days=7), ComparisonWindow("2W", "2 weeks", days=14), ComparisonWindow("3W",` |
| `MAX_WINDOW` | `ComparisonWindow(MAX_WINDOW_KEY, "full period")` |

| Class or function | Purpose |
| --- | --- |
| `class ComparisonWindow` | One earlier period to compare today's price with, such as one week or two years. Fields: key, spoken_label, days, months. |
| `rate_difference(difference_pct, benchmarks)` | The label for a price that is difference_pct above (+) or below (-) the average. |
| `describe_comparison(spoken_label, rating, difference_pct)` | The direction word and the plain sentence for one comparison. |
| `_window_start(latest_date, window, first_date)` | The first date of a window, or None when the data does not reach back that far. |
| `_build_window_result(window, prices, latest_date, current_price, benchmarks)` | Compare the current price with one window's average. |
| `build_buying_signal(gram_price_rows, requested_period, benchmarks)` | Compare the latest price with the average of every earlier window the data covers. The headline is the longest such window: for a one-year analysis it is the previous year, for "max" it is the full history. Labels use the given benchmarks, or the defaults from the settings. |

## `main/services/analysis/analysis_overview.py`

What the Price analysis hands to the language model.

The statistics are already final (analysis_statistics.py). They are only
rounded here and then placed into the prompt template
(prompt_templates/analysis_overview.txt); the model receives nothing it would
have to work out. The buying signal is deliberately not sent: it is shown on
screen as its own panel and the user can change its benchmarks.

| Constant | Value |
| --- | --- |
| `TEMPLATE_PATH` | `Path(__file__).parent / "prompt_templates" / "analysis_overview.txt"` |
| `PERIOD_DESCRIPTIONS` | `{ "5d": "the last 5 days", "1mo": "the last 1 month", "3mo": "the last 3 months", "6mo": "the last 6 months", ` |

| Class or function | Purpose |
| --- | --- |
| `_build_view_facts(analysis, period)` | Pick the figures of one price view that the model is told about. |
| `build_analysis_overview_facts(original_analysis, retail_analysis, period)` | The facts for the original and retail views. |
| `build_analysis_overview_subject(facts_by_view, retail_charge_pct)` | Fill the price analysis prompt template. |

## `main/services/analysis/analysis_service.py`

Price analysis orchestration.

Order of work (the AI model never decides or performs any step):

    1. retrieve gold and USD/INR history
    2. align the dates and convert to INR per gram
    3. calculate the statistics, for the original and the retail view
    4. check whether an AI model is available
    5. if it is, write the AI Overview from the final statistics

Steps 1 to 3 always run first. A missing or failing model only removes the
overview; the statistics are returned either way.

| Constant | Value |
| --- | --- |
| `GOLD_TICKER` | `"GC=F"` |
| `FX_TICKER` | `"INR=X"` |
| `DATA_INTERVAL` | `"1d"` |
| `TARGET_CURRENCY` | `"INR"` |
| `TARGET_UNIT` | `"gram"` |

| Class or function | Purpose |
| --- | --- |
| `class _AnalysisRun` | Everything one run needs while it works. Fields: period, retail_charge_pct, requested_model_id, ai_overview_enabled, progress, started_at. |
| `_AnalysisRun.run_id()` | The id of this run. |
| `_AnalysisRun.emit(event_type, message, artifact)` | Report a progress step. |
| `_AnalysisRun.keep(artifact, message)` | Record a produced file. |
| `_AnalysisRun.request_parameters()` | The inputs as echoed in the response and report. |
| `_require_observations(history, description)` | Return a history's observations, or fail if there are none. |
| `_report_gold_history(run, gold_history)` | Report the gold history and keep its files. |
| `_retrieve_market_data(run)` | Get gold and USD/INR history, reporting each step. |
| `_analyze_both_price_views(original_gram_rows, retail_gram_rows)` | Run the two independent analyses side by side. |
| `_process_market_data(run)` | Steps 1 to 3. Returns every processed result. |
| `_keep_report(run, processed, ai_overview)` | Write or rewrite the text report. |
| `_execute_analysis(run)` | Run every step and build the response. |
| `run_analysis(period, retail_charge_pct, model_id, progress_handler, ai_overview_enabled)` | Validate the inputs and run one price analysis. |

## `main/services/analysis/analysis_statistics.py`



| Class or function | Purpose |
| --- | --- |
| `class GoldAnalysis` | The statistics of one price series: the latest price and how it compares with the previous one. |
| `GoldAnalysis.__init__(latest_price, latest_observation_date, previous_price, previous_observation_date, one_session_change_pct, seven_day_change_pct, seven_day_reference_date, thirty_day_change_pct, thirty_day_reference_date, historical_high, historical_high_date, historical_low, historical_low_date, range_position_pct, distance_below_high_pct, observation_count, period_start, period_end)` | Keep the latest price and the previous observation. |
| `GoldAnalysis.to_dict()` | The statistics as they appear in the response. |
| `percentage_change(current, previous)` | Calculate percentage change safely. |
| `find_reference_observation(observations, target_date)` | Return the latest observation on or before target_date. This preserves the existing calendar-day reference policy and naturally handles weekends and market holidays. |
| `analyze_gold_history(observations)` | Calculate descriptive statistics using gold prices in INR per gram. The input must be the aligned/derived INR-per-gram dataset from conversion.py. No USD or INR-per-ounce values are analyzed here. |

## `main/services/forecast/forecast_artifacts.py`

Artifacts specific to the Forecast: training data, forecast points, report.

| Constant | Value |
| --- | --- |
| `FILENAME_FORECAST_REPORT` | `"forecast_report.txt"` |

| Class or function | Purpose |
| --- | --- |
| `build_forecast_training_artifact(training_rows, series_keys, frequency)` | The data the models were trained on, as CSV. |
| `build_forecast_points_artifact(forecast_points, series_keys, interval_level, frequency)` | The forecast and its bounds, as CSV. |
| `build_forecast_retail_artifact(retail_view, gram_key, interval_level, frequency)` | The retail view of the forecast, as CSV. |
| `build_forecast_report_artifact(run_id, request_parameters, data_summary, end_of_horizon, model_details, warnings, retail_view, ai_overview)` | The text report of a forecast run. |

## `main/services/forecast/forecast_overview.py`

What the Forecast hands to the language model.

Everything here is already calculated by the forecasting code: end-of-horizon
values, ranges, the path's highest and lowest points, and the backtest
results. This module only selects and rounds them, then places them into the
prompt template (prompt_templates/forecast_overview.txt). The model receives
no forecast points to scan and nothing to work out.

| Constant | Value |
| --- | --- |
| `TEMPLATE_PATH` | `Path(__file__).parent / "prompt_templates" / "forecast_overview.txt"` |
| `GOLD_USD_KEY` | `"gold_usd_per_ounce"` |
| `INR_PER_USD_KEY` | `"inr_per_usd"` |
| `GOLD_INR_GRAM_KEY` | `"gold_inr_per_gram"` |
| `FACT_KEYS_BY_SERIES` | `{ GOLD_USD_KEY: "gold_usd", INR_PER_USD_KEY: "inr_per_usd", GOLD_INR_GRAM_KEY: "gold_inr_per_gram", }` |

| Class or function | Purpose |
| --- | --- |
| `_round_series_summary(summary)` | Round one series' end-of-forecast figures. |
| `_find_path_extremes(path_values)` | The lowest and highest points along a forecast path. |
| `_summarize_backtest(model_details)` | Reduce the backtest to what the model needs to know. |
| `build_forecast_overview_facts(request_parameters, forecast, retail_view, model_details)` | The facts for the original and retail views. |
| `build_forecast_overview_subject(facts_by_view, retail_charge_pct)` | Fill the forecast prompt template. |

## `main/services/forecast/forecast_service.py`

Forecast orchestration: retrieve the maximum available history, convert it,
train the models, and assemble the API response and artifacts.

| Constant | Value |
| --- | --- |
| `HISTORY_PERIOD` | `"max"` |
| `DEFAULT_FORECAST_HORIZON_WEEKS` | `52` |
| `MAXIMUM_FORECAST_HORIZON_WEEKS` | `104` |
| `DEFAULT_FORECAST_FREQUENCY` | `"weekly"` |
| `SUPPORTED_FORECAST_FREQUENCIES` | `tuple(FREQUENCY_PROFILES)` |
| `GOLD_USD_KEY` | `"gold_usd_per_ounce"` |
| `INR_PER_USD_KEY` | `"inr_per_usd"` |
| `GOLD_INR_GRAM_KEY` | `"gold_inr_per_gram"` |
| `SERIES_KEYS` | `(GOLD_USD_KEY, INR_PER_USD_KEY, GOLD_INR_GRAM_KEY)` |
| `STATIC_CAVEATS` | `[ "This is a statistical projection from price history only. It does " "not model interest rates, central-bank` |
| `DAILY_CAVEAT` | `"Daily forecasts use business days (Monday to Friday) and ignore " "market holidays. The line shows the expect` |

| Class or function | Purpose |
| --- | --- |
| `_build_training_frame(converted_data, profile)` | Daily or weekly training data, requiring enough history. |
| `_build_forecast_dates(last_observation_date, steps, profile)` | The dates the forecast steps fall on. |
| `_assert_all_finite(values)` | Stop if a model produced a value that is not a number. |
| `_execute_forecast(run_id, horizon_weeks, profile, retail_charge_pct, requested_model_id, ai_overview_enabled, progress)` | Retrieve, train, forecast, backtest and build the response. |
| `run_forecast(horizon_weeks, frequency, retail_charge_pct, model_id, ai_overview_enabled, progress_handler)` | Validate the inputs and run one forecast. |

## `main/services/forecast/forecasting_models.py`

Price forecasting with scikit-learn, for weekly or daily steps.

Pure modelling code: no network access and no knowledge of the API layer.

Approach
--------
For one price series the target is the next period's log return. Features
are computed only from information available at the end of the current
period (lagged returns, rolling mean and volatility, distance from a long
moving average, medium-term momentum). A StandardScaler + RidgeCV pipeline
(alpha chosen with time-ordered cross-validation) predicts the next return,
and the forecast is produced recursively: each predicted price is appended
to the history and the features are recomputed for the following period.

A FrequencyProfile holds every window length that depends on the step size,
so weekly and daily forecasts share exactly the same code.

| Constant | Value |
| --- | --- |
| `CROSS_VALIDATION_SPLITS` | `5` |
| `RIDGE_ALPHA_CANDIDATES` | `np.logspace(-1, 4, 16)` |
| `MAX_RETURN_STD_MULTIPLE` | `4.0` |
| `INTERVAL_LEVEL` | `0.8` |
| `INTERVAL_Z_SCORE` | `1.2815515655446004` |
| `WEEKLY_PROFILE` | `FrequencyProfile( name="weekly", period_unit="weeks", steps_per_week=1, return_lags=(1, 2, 3, 4, 8, 13), retur` |
| `DAILY_PROFILE` | `FrequencyProfile( name="daily", period_unit="trading days", steps_per_week=5, return_lags=(1, 2, 3, 5, 10, 21)` |
| `FREQUENCY_PROFILES` | `{ WEEKLY_PROFILE.name: WEEKLY_PROFILE, DAILY_PROFILE.name: DAILY_PROFILE, }` |

| Class or function | Purpose |
| --- | --- |
| `class FrequencyProfile` | The settings that differ between daily and weekly forecasting: lags, windows and horizons. Fields: name, period_unit, steps_per_week, return_lags, return_mean_windows, return_volatility_windows, mean_reversion_window, momentum_window, backtest_horizons, backtest_step, backtest_max_origins, backtest_min_training, minimum_observations, chart_history_steps. |
| `FrequencyProfile.recent_window_length()` | History needed to compute the latest feature row. |
| `class FittedSeriesModel` | A trained model of one series, with the errors used to size its forecast range. Fields: pipeline, selected_alpha, out_of_fold_residuals, maximum_return_magnitude, training_row_count. |
| `get_feature_names(profile)` | The names of the model's input features. |
| `compute_feature_frame(log_prices, profile)` | Causal features: row t only uses log prices up to and including t. |
| `compute_latest_feature_row(recent_log_prices, profile)` | Features for the final period only, in plain numpy. Mirrors compute_feature_frame(...).iloc[-1] exactly (checked in the smoke test) but is far faster, which matters for the recursive loop. |
| `build_training_matrix(log_prices, profile)` | Turn log prices into features and next-step returns. |
| `create_forecasting_pipeline()` | The scaler and ridge regression used for every series. |
| `_estimate_out_of_fold_residuals(pipeline, feature_matrix, target_returns)` | Errors on data the model had not seen, from time-ordered folds. |
| `fit_series_model(log_prices, profile, estimate_residuals)` | Train the model of one series. |
| `forecast_log_price_path(model, log_prices, steps, profile)` | Recursive multi-step forecast; returns log prices for steps 1..N. |
| `build_interval_bounds(log_price_path, residual_std)` | Uncertainty grows with the square root of the horizon. |
| `run_walk_forward_backtest(gold_usd_prices, inr_per_usd_prices, grams_per_ounce, profile)` | Re-fit at several past origins, forecast the longest horizon, and compare with what actually happened. A no-change forecast is the baseline. |

## `main/services/savings/savings_artifacts.py`

Artifacts specific to the Savings (Lumpsum) comparison.

| Constant | Value |
| --- | --- |
| `FILENAME_SAVINGS_TIMELINE` | `"savings_timeline.csv"` |
| `FILENAME_SAVINGS_TIMELINE_RETAIL` | `"savings_timeline_retail.csv"` |
| `FILENAME_SAVINGS_REPORT` | `"savings_report.txt"` |

| Class or function | Purpose |
| --- | --- |
| `build_savings_timeline_artifact(timeline_rows, view_name)` | The day-by-day values of one view, as CSV. |
| `build_savings_report_artifact(run_id, request_parameters, views, warnings, ai_overview)` | The text report of a lump-sum comparison. |

## `main/services/savings/savings_calculations.py`

Pure calculations for the gold-versus-INR-savings comparison.

No network access and no knowledge of the API layer. Every function takes
plain numbers, arrays, or frames and returns plain Python values, so each
one can be checked on its own.

Conventions
-----------
* Rates are fractions here (0.065 is 6.5 percent). Percentages are returned
  as numbers such as 6.5 meaning 6.5 percent.
* Elapsed time is measured in actual days divided by 365.25.
* Interest follows the formula, so between compounding dates the balance
  rises smoothly instead of in steps. Final values at whole compounding
  periods match a bank's maturity amount.

| Constant | Value |
| --- | --- |
| `DAYS_PER_YEAR` | `365.25` |
| `TRADING_DAYS_PER_YEAR` | `252` |
| `SIMPLE_INTEREST` | `"simple"` |
| `SUPPORTED_COMPOUNDING_MODES` | `( SIMPLE_INTEREST, *COMPOUNDING_PERIODS_PER_YEAR, )` |
| `HOLDING_PERIOD_WINDOW_YEARS` | `(1, 3, 5, 10)` |
| `FULL_YEAR_TOLERANCE_DAYS` | `7` |
| `GOLD_PRICE_COLUMN` | `"gold_price_per_gram"` |
| `GOLD_VALUE_COLUMN` | `"gold_value"` |
| `INR_VALUE_COLUMN` | `"inr_value"` |

| Class or function | Purpose |
| --- | --- |
| `finite_or_none(number)` | JSON cannot carry NaN or infinity, so those become None. |
| `to_percent(fraction)` | A fraction as a percentage, keeping None. |
| `calculate_savings_growth_factor(annual_rate, compounding, elapsed_years)` | Return balance divided by principal after the elapsed time. |
| `calculate_effective_annual_yield(annual_rate, compounding)` | The yearly gain after compounding. None for simple interest. |
| `calculate_break_even_annual_rate(target_value, principal, compounding, holding_years)` | The nominal yearly rate at which savings would reach target_value. |
| `calculate_annualized_growth(start_value, end_value, holding_years)` | Compound annual growth rate as a fraction. |
| `build_value_timeline(dates, gold_price_per_gram, gold_grams, inr_principal, annual_rate, compounding)` | Daily value of the gold holding and of the savings balance. |
| `find_extreme_value(values, find_highest)` | The highest or lowest value and its date. |
| `calculate_max_drawdown(values)` | Worst fall from a running peak, as a negative percentage. |
| `calculate_annualized_volatility_pct(values)` | How much the value swings, scaled to a year. |
| `calculate_share_of_days_gold_ahead_pct(timeline, gold_cost, inr_principal)` | Share of days after the start on which gold's growth multiple beat the savings multiple. Multiples, not rupee values, so differing budgets still compare fairly. Gold's multiple starts from what was paid, which in the retail view is more than the day-one market value. |
| `decompose_currency_effect(window_frame, purchase_cost_multiplier)` | Split gold's rupee return into its parts: (1 + inr return) = (1 + usd gold) x (1 + usd/inr) x (1 + retail cost) The retail cost effect is the one-off loss from paying the retail charge on purchase and valuing the gold at the market price. It is zero in the original view, where the multiplier is 1. |
| `_last_position_on_or_before(index, boundary)` | The position of the last date not after a boundary. |
| `build_calendar_year_rows(timeline, gold_cost)` | Year-by-year change of both holdings. Each year runs from the last observation of the previous year, so the years chain without gaps. The first year starts from what was paid for the gold, so a retail charge shows up as a drag in the year of purchase. |
| `build_holding_period_outcomes(timeline, annual_rate, compounding, purchase_cost_multiplier)` | For each window length, every possible start date inside the selected range is treated as a purchase date held for that long. This shows how much the result depends on when you started. Windows overlap, so the counts are not independent samples. The multiplier is what is paid per unit of market value on purchase (1.15 for a 15 percent retail charge); gold is always valued at the market price. |

## `main/services/savings/savings_overview.py`

What the Savings (Lumpsum) tab hands to the language model.

The comparison, rates, drawdowns, calendar years and rolling holding periods
are all calculated by the savings code. This module selects the final
numbers, adds the few counts a reader cares about (how many calendar years
gold won, the best and worst year), rounds everything, and labels it.

| Constant | Value |
| --- | --- |
| `TEMPLATE_PATH` | `Path(__file__).parent / "prompt_templates" / "savings_overview.txt"` |
| `LEADER_DESCRIPTIONS` | `{ "gold": "gold finished ahead", "inr_savings": "the interest-bearing savings finished ahead", "tie": "gold an` |

| Class or function | Purpose |
| --- | --- |
| `_summarize_calendar_years(calendar_years)` | Reduce the yearly rows to the best, worst and counts. |
| `_build_view_facts(view, request)` | The figures of one view that the model is told about. |
| `build_savings_overview_facts(views, request)` | The facts for the original and retail views. |
| `build_savings_overview_subject(facts_by_view, retail_charge_pct)` | Fill the lump-sum savings prompt template. |

## `main/services/savings/savings_service.py`

Savings comparison orchestration: one amount of gold bought on a date
versus the same money kept in an interest-bearing INR account.

Reads the cached aligned history, validates the request, runs the pure
calculations, and assembles the API response and artifacts.

| Constant | Value |
| --- | --- |
| `DEFAULT_GOLD_GRAMS` | `1.0` |
| `DEFAULT_ANNUAL_INTEREST_RATE_PCT` | `6.5` |
| `DEFAULT_COMPOUNDING` | `"quarterly"` |
| `MAXIMUM_GOLD_GRAMS` | `1_000_000.0` |
| `MAXIMUM_INR_SAVINGS_AMOUNT` | `1_000_000_000_000.0` |
| `MAXIMUM_ANNUAL_INTEREST_RATE_PCT` | `50.0` |
| `TIE_TOLERANCE_PERCENTAGE_POINTS` | `0.005` |
| `TIMELINE_PRICE_DECIMALS` | `4` |
| `TIMELINE_VALUE_DECIMALS` | `2` |

| Class or function | Purpose |
| --- | --- |
| `build_static_caveats(retail_charge_pct)` | The limitations shown with every lump-sum result. |
| `get_savings_data_range()` | The first and last date a comparison can use. |
| `_validate_inputs(gold_grams, inr_savings_amount, annual_interest_rate_pct, compounding)` | Refuse amounts, rates or modes outside their limits. |
| `find_start_position(frame, requested_start_date, warnings)` | First observation on or after the requested date (a buyer cannot purchase before the date they chose). |
| `_build_summary(timeline, gold_grams, gold_cost, inr_principal, annual_rate, compounding, holding_years, holding_days, purchase_cost_multiplier)` | The headline comparison of gold against the savings account. |
| `_build_timeline_rows(timeline)` | The rounded daily rows of a view. |
| `_build_view(window_frame, purchase_cost_multiplier, gold_grams, user_inr_amount, annual_rate, compounding, holding_years, holding_days)` | One complete result. Gold is bought at the market price times the purchase multiplier (1 for the original view) and always valued at the market price, which is also what a seller would roughly receive. |
| `_execute_savings_comparison(run_id, requested_start_date, gold_grams, inr_savings_amount, annual_interest_rate_pct, compounding, retail_charge_pct, requested_model_id, ai_overview_enabled, progress)` | Load the history, calculate both views and build the response. |
| `run_savings_comparison(start_date, gold_grams, inr_savings_amount, annual_interest_rate_pct, compounding, retail_charge_pct, model_id, ai_overview_enabled, progress_handler)` | Validate the inputs and run one lump-sum comparison. |

## `main/services/savings_monthly/monthly_artifacts.py`

Artifacts specific to the Savings (Monthly) comparison.

| Constant | Value |
| --- | --- |
| `MONTHLY_INSTALLMENT_COLUMNS` | `[ "month", "rd_deposit_date", "gold_buy_date", "market_price_per_gram", "price_paid_per_gram", "grams_bought",` |
| `MONTHLY_TIMELINE_COLUMNS` | `[ "date", "gold_price_per_gram", "invested_inr", "rd_value", "grams_held", "gold_value", "average_cost_per_gra` |

| Class or function | Purpose |
| --- | --- |
| `_monthly_filename(base_name, view_name)` | The file name for one view. |
| `build_monthly_installments_artifact(installment_rows, view_name)` | Each month's purchase and deposit, as CSV. |
| `build_monthly_timeline_artifact(timeline_rows, view_name)` | The portfolio value over time, as CSV. |
| `build_monthly_report_artifact(run_id, request_parameters, views, skipped_months, warnings, ai_overview)` | The text report of a monthly comparison. |

## `main/services/savings_monthly/monthly_calculations.py`

Pure calculations for the monthly-investment comparison: a fixed rupee
amount put into gold every month versus the same amount paid into a
recurring deposit (RD).

No network access and no knowledge of the API layer.

Rules (all deliberate, all stated in the response warnings)
-----------------------------------------------------------
* RD installment: paid on the 1st of each month. If the chosen start date
  is later than the 1st, the first RD installment is paid on that date.
* Gold installment: the same amount is spent on one trading day between the
  1st and the 10th of that month, chosen by the buying rule. Until then the
  money is set aside, so it still counts as part of the gold portfolio.
* A month is used only if its whole buying window lies inside the data and
  inside the chosen range. Choosing the cheapest day of a window that has
  not finished could not be done in real life. RD skips the same months, so
  both sides always receive identical installments.
* Gold is bought at the market price times the purchase multiplier (1 for
  the original view, 1.15 for a 15 percent retail charge) and always valued
  at the market price.
* RD interest uses the formulas in savings_calculations: each installment
  grows from its payment date to the valuation date.

| Constant | Value |
| --- | --- |
| `BUY_RULE_LOWEST_IN_WINDOW` | `"lowest_in_window"` |
| `BUY_RULE_FIRST_TRADING_DAY` | `"first_trading_day"` |
| `SUPPORTED_BUY_RULES` | `(BUY_RULE_LOWEST_IN_WINDOW, BUY_RULE_FIRST_TRADING_DAY)` |
| `BUY_WINDOW_LAST_DAY` | `10` |
| `SKIP_WINDOW_ALREADY_PASSED` | `"window_already_passed"` |
| `SKIP_WINDOW_NOT_FINISHED` | `"window_not_finished"` |
| `SKIP_NO_DATA_IN_WINDOW` | `"no_data_in_window"` |
| `XIRR_LOWER_RATE` | `-0.99` |
| `XIRR_UPPER_RATE` | `100.0` |
| `BREAK_EVEN_LOWER_RATE` | `-0.5` |
| `BREAK_EVEN_UPPER_RATE` | `1.0` |
| `SOLVER_ITERATIONS` | `200` |

| Class or function | Purpose |
| --- | --- |
| `build_installment_schedule(market_prices, first_allowed_date, last_available_date, buy_rule)` | One row per usable month, plus a list of months that were left out. market_prices is the market INR price per gram indexed by trading day. Columns: month, deposit_date, buy_date, market_price, first_day_buy_date, first_day_price. The first-day columns are always filled so the timing advantage of the cheapest-day rule can be measured. |
| `calculate_rd_values(deposit_dates, valuation_dates, monthly_amount, annual_rate, compounding)` | Recurring-deposit balance on each valuation date. Only installments already paid by that date count; each grows from its own payment date. |
| `build_portfolio_timeline(trading_dates, market_prices, installments, grams_bought, monthly_amount, annual_rate, compounding)` | Daily value of both sides from the first payment to the last date. Money paid on the 1st but not yet spent on gold is counted as cash in the gold portfolio, so the gold line does not dip between the 1st and the buying day. |
| `thin_to_weekly(timeline)` | Last trading day of each week, plus the very first row. |
| `calculate_xirr(payment_dates, payment_amount, final_date, final_value)` | Yearly rate that makes equal payments on the given dates grow into final_value (money-weighted return, Actual/365.25). A fraction, or None when no rate in the search range fits. |
| `calculate_xirr.net_present_value(rate)` | Present value of the cash flows at a yearly rate. |
| `calculate_break_even_rd_rate(target_value, deposit_dates, final_date, monthly_amount, compounding)` | The flat nominal RD rate whose final balance equals target_value. |
| `calculate_break_even_rd_rate.balance_gap(rate)` | How far the deposit at this rate is from the gold value. |
| `_bisect_decreasing(function, lower, upper)` | Root of a decreasing function, or None if it is not bracketed. |
| `find_lead_extremes(timeline)` | The day gold was furthest ahead of, and furthest behind, the RD. |
| `calculate_share_of_days_gold_ahead_pct(timeline)` | The percentage of days on which gold was worth more. |
| `build_year_end_rows(timeline)` | Portfolio snapshot at the end of each calendar year (and at the end). |

## `main/services/savings_monthly/monthly_overview.py`

What the Savings (Monthly) tab hands to the language model.

Installments, XIRR, break-even rates, lead extremes and year-end snapshots
are all calculated by the monthly savings code. This module selects the
final numbers, adds a small count of year-ends won, rounds and labels them.

| Constant | Value |
| --- | --- |
| `TEMPLATE_PATH` | `Path(__file__).parent / "prompt_templates" / "savings_monthly_overview.txt"` |
| `LEADER_DESCRIPTIONS` | `{ "gold": "gold finished ahead", "inr_rd": "the recurring deposit finished ahead", "tie": "gold and the recurr` |
| `BUY_RULE_DESCRIPTIONS` | `{ "lowest_in_window": "each month's gold bought on the cheapest day from the 1st to the 10th", "first_trading_` |

| Class or function | Purpose |
| --- | --- |
| `_summarize_year_ends(year_end_rows)` | Reduce the year-end rows to what the model needs. |
| `_build_view_facts(view, request, skipped_month_count)` | The figures of one view that the model is told about. |
| `build_monthly_overview_facts(views, request, skipped_months)` | The facts for the original and retail views. |
| `build_monthly_overview_subject(facts_by_view, retail_charge_pct)` | Fill the monthly savings prompt template. |

## `main/services/savings_monthly/monthly_service.py`

Monthly-investment comparison: the same rupee amount every month, put into
gold (bought on the cheapest day of the 1st to 10th, by default) versus a
recurring deposit. Both the original and the retail view are computed in
one response.

Reads the cached aligned history, validates the request, runs the pure
calculations, and assembles the API response and artifacts. The rules are
documented in monthly_savings_calculations.

| Constant | Value |
| --- | --- |
| `DEFAULT_MONTHLY_INVESTMENT_INR` | `5_000.0` |
| `MAXIMUM_MONTHLY_INVESTMENT_INR` | `1_000_000_000.0` |
| `DEFAULT_ANNUAL_INTEREST_RATE_PCT` | `6.5` |
| `DEFAULT_COMPOUNDING` | `"quarterly"` |
| `DEFAULT_BUY_RULE` | `BUY_RULE_LOWEST_IN_WINDOW` |
| `TIE_TOLERANCE_PCT_OF_INVESTED` | `0.005` |
| `PRICE_DECIMALS` | `4` |
| `VALUE_DECIMALS` | `2` |
| `GRAM_DECIMALS` | `6` |
| `SKIP_EXPLANATIONS` | `{ SKIP_WINDOW_ALREADY_PASSED: ( "the start date is after the {last_day}th, so that month's buying " "window ha` |

| Class or function | Purpose |
| --- | --- |
| `build_monthly_caveats(retail_charge_pct, buy_rule)` | The limitations shown with every monthly result. |
| `_validate_inputs(monthly_investment_inr, annual_interest_rate_pct, compounding, buy_rule)` | Refuse amounts, rates or modes outside their limits. |
| `_describe_skipped_months(skipped_months)` | One sentence per reason, listing the months it affected. |
| `_round_timeline_rows(weekly_timeline)` | The rounded weekly rows of a view. |
| `_build_view(schedule, window_frame, monthly_amount, annual_rate, compounding, purchase_cost_multiplier)` | Calculate one complete view: purchases, deposits, summary and rows. |
| `_execute_monthly_comparison(run_id, requested_start_date, monthly_investment_inr, annual_interest_rate_pct, compounding, buy_rule, retail_charge_pct, requested_model_id, ai_overview_enabled, progress)` | Load the history, calculate both views and build the response. |
| `run_monthly_savings_comparison(start_date, monthly_investment_inr, annual_interest_rate_pct, compounding, buy_rule, retail_charge_pct, model_id, ai_overview_enabled, progress_handler)` | Validate the inputs and run one monthly comparison. |

## `main/services/shared/artifact_files.py`

Run artifacts: the intermediate datasets and text reports produced during a
run, delivered inline in the API response so anyone can inspect the data
behind the statistics and the AI Overview.

This module holds what every feature shares: the file structure, CSV
building, report formatting helpers, the AI Overview section for reports, the
run metadata, and the artifacts for the market datasets themselves (gold in
dollars, the exchange rate, gold converted to rupees) which the Historical
analysis and the Forecast both start from. Each feature builds its other
files in its own *_artifacts module.

| Constant | Value |
| --- | --- |
| `CSV_MEDIA_TYPE` | `"text/csv"` |
| `TEXT_MEDIA_TYPE` | `"text/plain"` |
| `NOT_AVAILABLE_TEXT` | `"not available"` |
| `FILENAME_GOLD_USD_PER_OUNCE` | `"gold_usd_per_ounce.csv"` |
| `FILENAME_GOLD_USD_PER_GRAM` | `"gold_usd_per_gram.csv"` |
| `FILENAME_USD_INR` | `"usd_inr.csv"` |
| `FILENAME_GOLD_INR_PER_OUNCE` | `"gold_inr_per_ounce.csv"` |
| `FILENAME_GOLD_INR_PER_GRAM` | `"gold_inr_per_gram.csv"` |

| Class or function | Purpose |
| --- | --- |
| `class ArtifactFile` | A downloadable file delivered inside a response: name, type, description and content. Fields: filename, media_type, description, row_count, content. |
| `build_csv_artifact(filename, description, column_names, rows)` | Build a CSV file from rows. |
| `format_report_value(value)` | One value as written in a text report. |
| `append_mapping_lines(lines, values, indent)` | Write nested values as indented report lines. |
| `build_ai_overview_report_lines(ai_overview)` | The AI Overview section of a text report. Always present, so a report says plainly when no overview was written and why, instead of silently leaving the section out. |
| `build_report_title(report_name)` | The first two lines of a text report: "<PROJECT NAME> <REPORT NAME>" underlined. |
| `build_run_metadata(artifact_files)` | Every artifact produced so far, in the order they were produced. |
| `build_gold_usd_per_ounce_artifact(gold_history)` | Gold in USD per troy ounce, as CSV. |
| `build_gold_usd_per_gram_artifact(gold_history)` | Gold in USD per gram, as CSV. |
| `build_usd_inr_artifact(usd_inr_history)` | The USD/INR rate, as CSV. |
| `build_gold_inr_per_ounce_artifact(converted_data)` | Gold in INR per troy ounce, as CSV. |
| `build_gold_inr_per_gram_artifact(converted_data)` | Gold in INR per gram, as CSV. |

## `main/services/shared/conversion.py`



| Constant | Value |
| --- | --- |
| `TROY_OUNCE_GRAMS` | `31.1034768` |

| Class or function | Purpose |
| --- | --- |
| `class GoldUsdPerOunceObservation` | One day's gold price in USD per troy ounce. Fields: date, gold_usd_per_ounce. |
| `class UsdInrObservation` | One day's USD/INR rate. Fields: date, inr_per_usd. |
| `class GoldInrPerOunceObservation` | One day's gold price in INR per ounce, with the inputs that produced it. Fields: date, gold_usd_per_ounce, inr_per_usd, gold_inr_per_ounce. |
| `class GoldInrPerGramObservation` | One day's gold price in INR per gram. Fields: date, gold_inr_per_ounce, gold_inr_per_gram. |
| `class DatasetMetadata` | Where a dataset came from and which dates it covers. Fields: name, source, ticker, unit, requested_period, first_observation_date, last_observation_date, observation_count. |
| `class ConvertedGoldData` | The four aligned datasets and their metadata. Fields: gold_usd_per_ounce, usd_inr, gold_inr_per_ounce, gold_inr_per_gram, metadata. |
| `_validate_observations(observations, instrument_name)` | Require sorted, unique, complete observations. |
| `_build_source_datasets(gold_history, usd_inr_history)` | Validate both downloads and name their values. |
| `_align_source_observations(gold_history, usd_inr_history)` | Align gold and USD/INR observations using an inner date join. Only dates for which both source series contain a valid observation are retained. No interpolation or forward-filling is performed. |
| `_build_inr_per_ounce_dataset(aligned)` | Multiply each day's gold price by that day's rate. |
| `_build_inr_per_gram_dataset(inr_per_ounce)` | Divide each ounce price into grams. |
| `_build_metadata(name, source, ticker, unit, requested_period, observations)` | Describe one dataset. |
| `convert_gold_history(gold_history, usd_inr_history, requested_period)` | Build all four v2 gold datasets from the two raw source histories. Source datasets: 1. Gold USD per troy ounce 2. USD/INR Derived datasets: 3. Gold INR per troy ounce 4. Gold INR per gram Date alignment uses the intersection of valid source dates. No missing values are fabricated through forward-fill or interpolation. |

## `main/services/shared/market_data.py`



| Constant | Value |
| --- | --- |
| `GOLD_TICKER` | `"GC=F"` |
| `USD_INR_TICKER` | `"INR=X"` |
| `SOURCE` | `"Yahoo Finance via yfinance"` |
| `SUPPORTED_HISTORY_PERIODS` | `( "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max", )` |

| Class or function | Purpose |
| --- | --- |
| `class MarketObservation` | One dated closing price. Fields: date, close. |
| `class GoldObservation` | A closing price of gold. |
| `class ExchangeRateObservation` | A closing exchange rate. |
| `class GoldHistory` | Gold observations with their ticker and source. Fields: ticker, source, observations, latest_observation_date. |
| `class UsdInrHistory` | Exchange rate observations with their ticker and source. Fields: ticker, source, observations, latest_observation_date. |
| `_download_close_observations(ticker, period, instrument_name, interval)` | Download and normalize daily closing-price observations. Handles both regular and MultiIndex column formats returned by yfinance. |
| `get_gold_history(period, ticker, interval)` | Download the gold futures history. |
| `get_usd_inr_history(period, ticker, interval)` | Download the USD/INR history. |

## `main/services/shared/market_data_maintenance.py`

Background upkeep of the saved market data, running while the server runs:

    1. at startup, remove expired copies, then fetch every period that is not
       already saved (the server answers requests meanwhile);
    2. afterwards, once per cleanup interval, remove expired copies.

Cleanup never downloads: the next request that needs a period fetches it.
A plain thread is enough, so there is no scheduler dependency and no operating
system cron entry to set up.

| Constant | Value |
| --- | --- |
| `WARMUP_PERIODS` | `("1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "max")` |
| `STOP_WAIT_SECONDS` | `5.0` |

| Class or function | Purpose |
| --- | --- |
| `class MarketDataMaintenance` | The background thread that warms up the saved data at startup and removes expired copies on an interval. |
| `MarketDataMaintenance.__init__(warmup_enabled, cleanup_interval_seconds)` | Prepare the thread without starting it. |
| `MarketDataMaintenance.start()` | Start the upkeep. |
| `MarketDataMaintenance.stop()` | Ask the thread to stop and wait briefly. |
| `MarketDataMaintenance._cleanup()` | Remove expired data, logging any failure. |
| `MarketDataMaintenance._warm_up()` | Fetch every offered period that is not already saved. |
| `MarketDataMaintenance._run()` | Clean up, warm up, then clean up on each interval. |

## `main/services/shared/market_data_store.py`

Saved copies of the market datasets, so repeated requests skip Yahoo Finance.

One folder per history period under the artifacts directory:

    artifacts/1y/gold_usd_per_ounce.csv    read back for calculations
    artifacts/1y/usd_inr.csv               read back for calculations
    artifacts/1y/gold_usd_per_gram.csv     derived, kept for inspection
    artifacts/1y/gold_inr_per_ounce.csv    derived, kept for inspection
    artifacts/1y/gold_inr_per_gram.csv     derived, kept for inspection
    artifacts/1y/manifest.json             when fetched, and a checksum per file

Only market data is saved. Nothing that depends on a user's input (retail
charge, dates, amounts, model) ever reaches this module.

A saved copy is used while it is younger than the configured maximum age.
Anything missing, expired, damaged or unexpected counts as "not saved" and is
downloaded again. A failure to save never fails the request.

Safety rules:
    * folder names come only from SUPPORTED_HISTORY_PERIODS and file names
      only from the constants here, so no request value becomes part of a path;
    * symbolic links are never read, written through or deleted through;
    * files are written to a temporary name and then renamed, the manifest
      last, and every file is checked against the manifest when read;
    * cleanup removes only the files this module writes.

The checksums catch damaged and half-written files. They do not protect
against someone who already has write access to the artifacts folder.

| Constant | Value |
| --- | --- |
| `INSTRUMENT_GOLD` | `"gold"` |
| `INSTRUMENT_USD_INR` | `"usd_inr"` |
| `MANIFEST_FILE_NAME` | `"manifest.json"` |
| `MANIFEST_VERSION` | `1` |
| `MAXIMUM_SAVED_FILE_BYTES` | `10 * 1024 * 1024` |
| `TEMPORARY_FILE_PREFIX` | `".tmp-"` |
| `SAVED_FILE_NAMES` | `( MANIFEST_FILE_NAME, FILENAME_GOLD_USD_PER_OUNCE, "gold_usd_per_gram.csv", FILENAME_USD_INR, "gold_inr_per_ou` |

| Class or function | Purpose |
| --- | --- |
| `class InstrumentDownloadError` | A download failed; says which of the two series it was, and hands over the gold history if that part had already arrived. |
| `InstrumentDownloadError.__init__(instrument, message, gold_history)` | Keep which series failed and any gold history already fetched. |
| `class MarketSnapshot` | Both series of one period and when they were fetched. Fields: gold_history, usd_inr_history, fetched_at. |
| `_current_time()` | The time now, in UTC. |
| `_is_fresh(fetched_at)` | Whether data this old may still be used. |
| `_period_directory(period)` | The folder of a known period; refuses any other name. |
| `_read_saved_file(path)` | Read a regular file of reasonable size. |
| `_read_manifest(directory)` | The fetch time and the file checksums, or ValueError. |
| `_parse_observations(content, value_column)` | Strictly parse a saved source CSV; raises ValueError on anything odd. |
| `_build_history(ticker, observations)` | Rebuild a history from saved observations. |
| `_load_snapshot(period)` | The saved copy of a period, or None if it cannot be trusted. |
| `_write_atomically(path, content)` | Write through a temporary file so readers never see half a file. |
| `_build_saved_artifacts(period, snapshot)` | The five CSV files saved for a period. |
| `_save_snapshot(period, snapshot)` | Best effort: a problem is logged and the downloaded data is still used. |
| `_download_snapshot(period)` | Fetch both series for a period. |
| `get_market_snapshot(period)` | Gold and USD/INR history for one period: the saved copy when it is fresh, else downloaded now and saved. Raises InstrumentDownloadError. |
| `_is_expired_on_disk(directory)` | Whether a period folder holds nothing that could be served. |
| `_remove_file(path)` | Delete one file, reporting whether it was removed. |
| `remove_expired_snapshots()` | Delete expired or unusable saved data. Returns the periods cleared. |

## `main/services/shared/market_history_cache.py`

The full aligned gold and USD/INR history as a data frame, for the savings tabs.

The data comes from the saved market snapshots (market_data_store), which
decide whether a download is needed. The last good frame is also kept in
memory: if a refresh fails, it is returned and flagged as stale so the caller
can tell the user. Without any copy the failure is raised as
MarketDataUnavailableError.

| Constant | Value |
| --- | --- |
| `HISTORY_PERIOD` | `"max"` |
| `GOLD_USD_PER_OUNCE_COLUMN` | `"gold_usd_per_ounce"` |
| `INR_PER_USD_COLUMN` | `"inr_per_usd"` |
| `GOLD_INR_PER_GRAM_COLUMN` | `"gold_inr_per_gram"` |

| Class or function | Purpose |
| --- | --- |
| `class AlignedMarketHistory` | Aligned daily history indexed by date (ascending, unique). Treat the frame as read-only: callers must copy before changing it. Fields: aligned_frame, fetched_at, is_stale. |
| `_load_aligned_history()` | The aligned frame and when its data was fetched (local time). |
| `clear_market_history_cache()` | Forget the saved copy. Used by tests. |
| `get_aligned_market_history()` | The full aligned history, or the last good copy if a refresh fails. |

## `main/services/shared/overview_figures.py`

Rounding rules for the figures handed to the language model.

The model copies numbers; it must never see 8123.456789012 and be tempted to
shorten it. Every number that goes into an overview is rounded here, once,
with a fixed number of decimals per kind of number, so what the model copies
is exactly what a person would read.

| Constant | Value |
| --- | --- |
| `RUPEE_DECIMALS` | `2` |
| `PERCENT_DECIMALS` | `2` |
| `RATIO_DECIMALS` | `3` |
| `GRAM_DECIMALS` | `4` |

| Class or function | Purpose |
| --- | --- |
| `round_number(value, decimals)` | Round a number, passing None and non-finite values through as None. |
| `round_selected(source, rupee_keys, percent_keys, ratio_keys, gram_keys)` | Pick the named keys out of a mapping and round each by its kind. |
| `_decimals_for_key(key_name)` | How many decimals a figure is rounded to, judged by its name. |
| `round_tree(value, key_name)` | Round every float in nested data by what its key name says it is: percentages and percentage points, gram amounts, ratios, or rupees. Integers, text and dates are left exactly as they are. |

## `main/services/shared/retail_pricing.py`

Retail price view of gold.

The converted price (gold in USD per ounce x USD/INR, per gram) is an
international reference price. A buyer in India pays more: import duty, GST,
making charges, and a dealer spread. This module approximates that with one
flat percentage added on top of the converted INR price.

Only prices in rupees per gram or per ounce are marked up. Gold in USD and
the USD/INR rate are market data and are never changed. Percentage changes
are identical in both views; only rupee amounts differ.

Every pipeline (analysis, forecast, savings) builds the retail view here,
so the screen and the downloadable files cannot disagree.

| Constant | Value |
| --- | --- |
| `DEFAULT_RETAIL_CHARGE_PCT` | `15.0` |
| `MINIMUM_RETAIL_CHARGE_PCT` | `0.0` |
| `MAXIMUM_RETAIL_CHARGE_PCT` | `100.0` |
| `VIEW_ORIGINAL` | `"original"` |
| `VIEW_RETAIL` | `"retail"` |

| Class or function | Purpose |
| --- | --- |
| `validate_retail_charge_pct(retail_charge_pct)` | Return the percentage as a float, or raise ValueError. |
| `retail_multiplier(retail_charge_pct)` | 1.15 for a 15 percent retail charge. |
| `format_charge_label(retail_charge_pct)` | 15.0 becomes '15', 12.5 stays '12.5'. |
| `build_retail_gold_datasets(converted_data, retail_charge_pct)` | Retail versions of the two rupee datasets from conversion.py. The USD price and the exchange rate on each ounce row are left as they are, so a retail ounce row no longer equals USD x INR: the difference is exactly the retail charge. |
| `build_retail_forecast_view(retail_charge_pct, forecast_points, end_of_horizon_gram, history_points, gram_key)` | Retail versions of the INR-per-gram forecast outputs. The forecast itself is made on the converted series. A flat multiplier leaves every return, and so every model decision, unchanged: the retail path is the original path times the multiplier (checked against the real models in the project's verification run). Percentage values (change, backtest error) therefore stay as they are and are not repeated here. |

## `main/services/shared/run_progress.py`

Progress of a run, shown live on screen as "Agent progress".

Every tab (Price analysis, Forecast, both Savings comparisons) reports
what it is doing as it works: each step, each file produced, and the AI
Overview steps. The live endpoints stream these events to the browser; the
plain endpoints ignore them. Each event is also written to the system log,
tagged with the run id.

Event types: START, STEP, SUCCESS, MODEL, WARNING, ARTIFACT, INFO.

| Class or function | Purpose |
| --- | --- |
| `class ProgressEvent` | One step of a run as the screen shows it, optionally carrying a file. Fields: type, message, timestamp, artifact. |
| `create_progress_event(event_type, message, artifact)` | Build a timestamped progress event. |
| `class RunProgress` | Reports the steps of one run and collects the files it produces. |
| `RunProgress.__init__(run_id, progress_handler)` | Start collecting the steps and files of one run. |
| `RunProgress.emit(event_type, message, artifact)` | Log a step and pass it to the listener. |
| `RunProgress.keep(artifact, message)` | Store a produced file (replacing an earlier one of the same name) and report it. |
| `RunProgress.metadata()` | The files produced so far. |

## `main/services/trend/headline_relevance.py`

Scores how likely a headline is to be about the gold move being studied.

A small local classifier (TF-IDF with logistic regression) learns "is this
about the gold market price?" from training_data/headlines.csv. Direction is
judged separately: a headline that says the opposite of the trend is marked
down. Add labelled headlines to the CSV to improve the scores.

| Constant | Value |
| --- | --- |
| `TRAINING_DATA_PATH` | `Path(__file__).parent / "training_data" / "headlines.csv"` |
| `_UP_PATTERN` | `re.compile( r"\b(surg\w*\|soar\w*\|rall(?:y\|ies\|ied)\|jump\w*\|ris(?:e\|es\|ing)\|rose\|gain\w*\|climb\w*\|"` |
| `_DOWN_PATTERN` | `re.compile( r"\b(fall\w*\|fell\|drop\w*\|slump\w*\|plung\w*\|crash\w*\|dip\w*\|declin\w*\|slid\w*\|" r"tumbl\w` |
| `_NUMBER_PATTERN` | `re.compile(r"\d[\d,.]*")` |
| `_GOLD_PATTERN` | `re.compile(r"\b(gold\|bullion\|yellow metal)\b")` |
| `NEUTRAL_DIRECTION_FACTOR` | `0.9` |
| `MIXED_DIRECTION_FACTOR` | `0.85` |
| `OPPOSITE_DIRECTION_FACTOR` | `0.35` |
| `NO_GOLD_FACTOR` | `0.5` |

| Class or function | Purpose |
| --- | --- |
| `_normalise(title)` | Hide direction words and figures so the model learns the topic only. |
| `_get_classifier()` | Train the headline classifier once and reuse it. |
| `_direction_factor(title, direction)` | Lower the score of a headline that points the opposite way. |
| `score_headlines(titles, direction)` | One confidence from 0 to 1 for each title, in the same order. |

## `main/services/trend/trend_detection.py`

Finds the spikes and falls in a daily price series.

A rolling average removes day-to-day noise. A trend ends only when that
average turns back from its extreme by a set share of the move threshold.
The turning day is then snapped to the real highest (or lowest) price
nearby, and becomes the inference date. A trend still running at the end of
the data has not turned yet, so it is deliberately not reported.

| Constant | Value |
| --- | --- |
| `DIRECTION_SPIKE` | `"spike"` |
| `DIRECTION_FALL` | `"fall"` |
| `PRICE_KEY` | `"gold_inr_per_gram"` |

| Class or function | Purpose |
| --- | --- |
| `class TrendPeriod` | One spike or fall: its direction, dates, prices and size of move. Fields: direction, trend_start_date, trend_end_date, inference_date, trend_sessions, start_price, inference_price, move_pct. |
| `_find_turning_points(smoothed, reversal)` | Confirmed turning points as (index, is_peak), oldest first. |
| `detect_trend_periods(rows, threshold_pct, rolling_window, reversal_ratio)` | Every confirmed move of at least threshold_pct, oldest first. |

## `main/services/trend/trend_news.py`

Searches the Google News RSS feed for headlines from a trend period.

| Constant | Value |
| --- | --- |
| `NEWS_SEARCH_URL` | `"https://news.google.com/rss/search"` |
| `ALLOWED_LINK_PREFIX` | `"https://news.google.com/"` |
| `MAXIMUM_FEED_BYTES` | `2 * 1024 * 1024` |
| `MAXIMUM_TITLE_CHARACTERS` | `300` |
| `SPIKE_QUERY` | `"gold price (surge OR rally OR jumps)"` |
| `FALL_QUERY` | `"gold price (falls OR drops OR slumps)"` |

| Class or function | Purpose |
| --- | --- |
| `class NewsFeedError` | The feed could not be downloaded or read. |
| `class NewsArticle` | One headline with its link, publisher and date. Fields: title, link, publisher, published_date. |
| `build_news_search_url(direction, start_date, inference_date)` | The Google News search for one trend period. |
| `parse_news_feed(feed_bytes, start_date, inference_date)` | The dated, linkable articles of the feed that fall inside the period. |
| `fetch_news_articles(direction, start_date, inference_date, timeout_seconds)` | Download and parse the headlines of a period. |

## `main/services/trend/trend_overview.py`

What the Trend analysis hands to the language model.

| Constant | Value |
| --- | --- |
| `TEMPLATE_PATH` | `Path(__file__).parent / "prompt_templates" / "trend_overview.txt"` |
| `MAXIMUM_PER_DIRECTION_IN_PROMPT` | `4` |

| Class or function | Purpose |
| --- | --- |
| `_largest(periods)` | The period with the biggest move. |
| `build_trend_overview_facts(spikes, falls, history_period, data_start, data_end, spike_threshold_pct, fall_threshold_pct)` | The spikes, falls and headlines the model is told about. |
| `build_trend_overview_subject(facts)` | Fill the trend prompt template. |

## `main/services/trend/trend_service.py`

Trend analysis orchestration.

    1. retrieve gold and USD/INR history, convert to INR per gram
    2. find the spikes and falls
    3. search the news for each and score the headlines
    4. write the AI Overview, if wanted and a model is available

A failed news search only empties that period; the trends are still returned.

| Constant | Value |
| --- | --- |
| `MINIMUM_THRESHOLD_PCT` | `0.5` |
| `MAXIMUM_THRESHOLD_PCT` | `50.0` |
| `SELECTION_LARGEST` | `"largest"` |
| `SELECTION_LATEST` | `"latest"` |
| `SELECTION_EARLIEST` | `"earliest"` |
| `SUPPORTED_SELECTIONS` | `(SELECTION_LARGEST, SELECTION_LATEST, SELECTION_EARLIEST)` |
| `MAXIMUM_ARTICLES_PER_PERIOD` | `5` |
| `NEWS_WORKER_COUNT` | `4` |
| `NEWS_FOUND` | `"found"` |
| `NEWS_NONE_RELEVANT` | `"none_relevant"` |
| `NEWS_UNAVAILABLE` | `"unavailable"` |

| Class or function | Purpose |
| --- | --- |
| `class TrendOptions` | What the user asked for, with every default already filled in. Fields: period, start_date, end_date, spike_threshold_pct, fall_threshold_pct, selection, limit. |
| `TrendOptions.range_description()` | The chosen period or dates, for messages. |
| `_load_price_rows(options, progress)` | INR per gram prices inside the chosen range. |
| `_select_periods(periods, selection, limit)` | The wanted periods, newest first. The input is oldest first. |
| `_attach_news(trend, settings)` | Add the relevant headlines to one trend period. |
| `_as_spreadsheet_text(value)` | Stop a headline from being run as a formula when the CSV is opened. |
| `_build_artifacts(direction, periods)` | The periods and headlines of one direction, as two CSV files. |
| `_execute(options, model_id, ai_overview_enabled, progress)` | Detect trends, gather news and build the response. |
| `run_trend_analysis(period, start_date, end_date, spike_threshold_pct, fall_threshold_pct, selection, limit, model_id, progress_handler, ai_overview_enabled)` | Validate the inputs and run one trend analysis. |
