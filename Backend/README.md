# Backend

FastAPI service behind the app. It downloads gold and USD/INR history, calculates every statistic in Python, and (optionally) asks a local Ollama model to write an **AI Overview** from the finished numbers. The project name comes from `APP_PROJECT_NAME` in `.env`.

## Run

From this folder:

```
pip install -r requirements.txt
python -m uvicorn main.app:app --reload
```

Tests: `pip install -r requirements-dev.txt`, then `python -m pytest`.

## The request flow (every function)

```
request arrives
  -> input validated and logged
  -> data loaded and ALL statistics calculated          (Python only, steps reported live)
  -> did the user turn the AI Overview off?
       yes -> statistics returned, ai_overview.status = "skipped"   (no model is even checked)
       no  -> is an AI model available?                              (checked only now)
                yes -> the model summarizes the final statistics -> overview included
                no  -> statistics returned, ai_overview.status = "unavailable"
```

Every function has two endpoints: a plain one (`POST /api/forecast`) and a live one (`POST /api/forecast/stream`, server-sent events). The frontend uses the live ones, so every function shows **Agent progress** while it works: each step, each file as it is produced, and the AI Overview steps. Events are `status`, `artifact`, then `final` (the standard success response) or `error` (the standard error response).

The header dropdown's "No AI Overview" choice sends `ai_overview_enabled: false`. Every request body also accepts `model` (absent means `APP_DEFAULT_MODEL`).

The model never fetches data, calls tools or calculates. Its failure (stopped Ollama, timeout, bad answer) never fails the request: the response carries `ai_overview.status` of `generated`, `unavailable`, `failed` or `skipped`, with a reason.

## Saved market data

Downloads from Yahoo Finance are saved under `artifacts/`, one folder per history period, and reused for 24 hours.

- At startup the server fetches, in the background, every period the screens offer that is not already saved.
- A request uses the saved copy when it is fresh. Otherwise it downloads and saves it.
- A background thread deletes expired copies every 24 hours. It never downloads. No operating system cron job is needed.
- Only market data is saved. Retail prices, statistics, forecasts, reports and anything else that depends on user input are calculated per request.

To force a fresh download, delete the `artifacts/` folder. Prices can be up to 24 hours old, so "latest price" means the latest price at the time of the download.

## How the prompt is built

Each function has one prompt template, a plain text briefing written in sentences with placeholders for the finished statistics:

```
services/analysis/prompt_templates/analysis_overview.txt
services/forecast/prompt_templates/forecast_overview.txt
services/savings/prompt_templates/savings_overview.txt
services/savings_monthly/prompt_templates/savings_monthly_overview.txt
```

Once the statistics are final they are rounded, then poured into the template (the engine is in `core/llm/overview_prompts.py`), so the model reads "The latest price is 5,123.46 rupees per gram." and not `latest_price: 5123.456`. Nothing is dropped; the template tells the model to pick the two or three facts that matter for the values it sees. Edit a template and restart; no code changes are needed. The buying signal is not sent to the model.

Template syntax: `{path.to.value|format}` (formats: `rupees dollars number integer percent signed_percent trimmed_percent grams date yes_no text`), `[[an optional sentence {x}]]` (dropped when any value inside is missing), and `{{each path.to.list}} ... {{end}}` for lists. A wrong placeholder raises an error, and the tests render every template against a real result.

A prompt is about 1,250 to 1,500 tokens. The context window is always sent explicitly (`APP_MODEL_CONTEXT_TOKENS`) because Ollama silently cuts a prompt that does not fit its small default, and the answer length is capped (`APP_MODEL_MAX_OUTPUT_TOKENS`). A prompt over `APP_PROMPT_TOKEN_BUDGET` is logged as a warning.

**The answer is cleaned.** Small models answer in markdown (`**bold**`, `### headings`, bullet lists) even when told not to. `clean_overview_text` (in `core/llm/overview_text.py`) strips headings, bold and italics, code marks, links, tables, quotes, bullets and emoji, turns list items into sentences, and joins the lines of each paragraph. The system prompt also asks for plain text. After writing, every number in the overview is compared with the statistics it was given; numbers that match nothing are written to the system log.

## Buying signal (Price analysis)

`services/analysis/analysis_buying_signal.py` compares today's price with the average of each earlier window (1W, 2W, 3W, 1M, 2M, 3M, 6M, 9M, 1Y, 2Y, 3Y, 5Y, 10Y, and MAX when the period is max) that the downloaded data covers, and labels each Best, Good, Okay, Bad or Terrible by benchmark percentages:

| Label | Rule | Default (`.env`) |
| --- | --- | --- |
| Best | at least this much cheaper than the average | `APP_BUYING_SIGNAL_BEST_PCT=10` |
| Good | at least this much cheaper | `APP_BUYING_SIGNAL_GOOD_PCT=3` |
| Okay | anything in between | |
| Bad | at least this much pricier | `APP_BUYING_SIGNAL_BAD_PCT=3` |
| Terrible | at least this much pricier | `APP_BUYING_SIGNAL_TERRIBLE_PCT=10` |

The response carries the gap for every window and the benchmarks used, so the frontend lets the user type their own and relabels the results in the browser without a new request. Good must not exceed Best and Bad must not exceed Terrible, or all four fall back to the defaults.

## Layout

```
main/
  app.py                  wiring only: settings, logging, middleware, handlers, routers
  api/                    everything URL related, one folder per function (mirrors the frontend)
    api_routes.py         the central registry of every path
    shared/               system_router (health, models), request_fields, run_event_stream
    analysis/ forecast/ savings/ savings_monthly/
                          one router file each: request body, plain endpoint, live stream
  core/                   generic infrastructure, nothing function specific
    config/               settings.py: every setting, read once, plus the .env reader
    errors/               application_errors.py (all expected failures) and
                          exception_handlers.py (the one global handler)
    responses/            api_response.py: the standard response format
    logging/              system_logging.py (systemlog.txt and the request id),
                          request_logging_middleware.py (logs every input)
    llm/                  llm_gateway.py (the single door to the model),
                          ai_overview_service.py, overview_prompts.py (rules and the
                          template engine), overview_text.py (cleaning, parsing, figure check),
                          model_pipelines.py (provider contract, Ollama, model discovery)
  services/               the work, one folder per function plus shared/
    shared/               market data, conversion, retail pricing, cache, artifact files, run progress
    analysis/ forecast/ savings/ savings_monthly/
                          calculations, artifacts (files), overview facts, the service,
                          prompt_templates/ (the text template for that function)
test/                     same folders as main/, one test_<name>.py per file
  live_smoke/             scripts for a RUNNING server (manual, not collected by pytest)
```

`test/test_structure_mirror.py` fails if a main file has no test, or a test has no main file.

## Response format

Every endpoint, success or failure, answers:

```json
{
  "success": true,
  "responseDetails": { "message": "...", "code": "FORECAST_GENERATED", "requestId": "...", "timestamp": "..." },
  "otherData": { },
  "errors": []
}
```

On failure `success` is false, `errors` lists `code`, `message` and (when one input is to blame) `field`, and `otherData.metadata` holds files produced before the failure. Unexpected bugs return a generic message plus the `requestId`; the stack trace goes to the system log only. The frontend reads this shape in one place: `Frontend/src/api/httpClient.ts`.

## Logging

`logs/systemlog.txt` is the operational log (rotating, 5 MB x 5 files). Every request writes an `INPUT` line (method, path, sanitized inputs) before any work and a `RESPONSE` line with status and duration. Every line carries `req=<requestId>`, which is also returned as the `X-Request-ID` header. Secrets in inputs are redacted, and every model call is logged with its purpose, size and duration (`APP_LOG_LEVEL=DEBUG` also logs the full prompt and answer).

## Settings: the .env file

Everything tunable lives in `Backend/.env`, one documented `NAME=value` per line: the project name, the model's timeout, context window, answer length, temperature and keep-alive, the prompt budget, the buying signal benchmarks, saved market data age and cleanup, CORS origins, request size limit and logging. Edit, save, restart.

Real environment variables win over the file, and the file wins over the built-in defaults. A missing or invalid value falls back to its default with a warning in the system log. `APP_ENV_FILE` points to a different file. Keep `APP_MODEL_TIMEOUT_SECONDS` below the frontend wait (`VITE_REQUEST_TIMEOUT_MS` in `Frontend/.env`).

## Adding an overview to a new function

1. In the function's `services/<name>/` folder write `prompt_templates/<name>_overview.txt`, the briefing with placeholders.
2. Write `<name>_overview.py`: a function that selects and rounds the final numbers into facts per view, and one that fills the template into an `OverviewSubject`.
3. After the function's processing, call `generate_ai_overview(subject, facts_by_view, model_id, report_progress=progress.emit, enabled=ai_overview_enabled)` and put `overview.to_dict()` in the result as `ai_overview`.
4. Add `model` and `ai_overview_enabled` to the request schema using `model_id_field()` and `ai_overview_enabled_field()`, and a live endpoint with `build_event_stream_response`.

## Trend analysis

`POST /api/trend` and `/api/trend/stream`: `period` or `start_date`/`end_date`, optional `spike_threshold_pct`, `fall_threshold_pct` (0.5 to 50), `selection` (`largest`, `latest`, `earliest`), `limit` (1 to 25, applied to spikes and falls separately), `model`, `ai_overview_enabled`.

1. INR-per-gram prices are smoothed with a rolling average. A trend ends when the average turns back by `APP_TREND_REVERSAL_RATIO` of the threshold.
2. The turn is snapped to the real high or low (the inference date). A trend that has not turned yet is not reported.
3. Google News RSS is searched for each period. Headlines are scored by a small local classifier (`services/trend/headline_relevance.py`), trained at first use from `training_data/headlines.csv`. Add labelled rows there to improve it.
4. The confidence is a relevance estimate, not proof that the story caused the move.

The `APP_TREND_*` and `APP_NEWS_TIMEOUT_SECONDS` settings are explained in `.env`.

## Input validation

Every `/api` request passes `main/api/validation/` before any endpoint code runs. Allowed keys and values are listed per route in `request_rules.py`; anything else is a 400. A new route or field must be added there.
