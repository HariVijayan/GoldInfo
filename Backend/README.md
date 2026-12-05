# GoldInfo backend

FastAPI service behind the GoldInfo app. It downloads gold and USD/INR history, calculates every statistic in Python, and (optionally) asks a local Ollama model to write an **AI Overview** from the finished numbers.

## Run

From this folder:

```
pip install -r requirements.txt
uvicorn main.app:app --reload
```

Tests: `pip install -r requirements-dev.txt`, then `python -m pytest`.

## The request flow (every tab)

```
request arrives
  -> input validated and logged
  -> data downloaded and ALL statistics calculated      (Python only)
  -> did the user turn the AI Overview off?
       yes -> statistics returned, ai_overview.status = "skipped"   (no model is even checked)
       no  -> is an AI model available?                              (checked only now)
                yes -> the model summarizes the final statistics -> overview included
                no  -> statistics returned, ai_overview.status = "unavailable"
```

The header dropdown's "No AI Overview" choice sends `ai_overview_enabled: false`. Every request body also accepts `model` (the chosen model; absent means the server default).

The model never fetches data, calls tools or calculates. Its failure (stopped Ollama, timeout, bad answer) never fails the request: the response carries `ai_overview.status` of `generated`, `unavailable`, `failed` or `skipped`, with a reason.

After writing, every number in the overview is compared with the statistics it was given. Numbers that match nothing are listed in `ai_overview.grounding.unverified_figures` and written to the system log (the screen shows a generic "can be wrong, verify" note instead).

## How the prompt is built

Each tab has one prompt template, a plain text briefing written in sentences with placeholders for the finished statistics:

```
services/analysis/prompt_templates/analysis_overview.txt
services/forecast/prompt_templates/forecast_overview.txt
services/savings/prompt_templates/savings_overview.txt
services/savings_monthly/prompt_templates/savings_monthly_overview.txt
```

Once the statistics are final they are rounded, then poured into the template (`core/llm/prompt_templates.py`), so the model reads "The latest price is 5,123.46 rupees per gram." and not `latest_price: 5123.456`. Nothing is dropped; the template tells the model to pick the two or three facts that matter for the values it sees. Edit a template and restart; no code changes are needed.

Template syntax: `{path.to.value|format}` (formats: `rupees dollars number integer percent signed_percent trimmed_percent grams date yes_no text`), `[[an optional sentence {x}]]` (dropped when any value inside is missing), and `{{each path.to.list}} ... {{end}}` for lists. A wrong placeholder raises an error, and the tests render every template against a real result, so a typo cannot ship.

A prompt is estimated to be about 1,250 to 1,500 tokens today. The context window is always sent explicitly (`GOLDINFO_MODEL_CONTEXT_TOKENS`) because Ollama silently cuts a prompt that does not fit its small default, and the answer length is capped (`GOLDINFO_MODEL_MAX_OUTPUT_TOKENS`), so a small model cannot ramble until the timeout. A prompt over `GOLDINFO_PROMPT_TOKEN_BUDGET` is logged as a warning.

## Buying signal (Historical analysis)

`services/analysis/analysis_buying_signal.py` compares today's price with the average of each earlier window (1W, 2W, 3W, 1M, 2M, 3M, 6M, 9M, 1Y, 2Y, 3Y, 5Y, 10Y, and MAX when the period is max) that the downloaded data covers, and labels each Best, Good, Okay, Bad or Terrible. The bands widen with the square root of the window length (a 2% gap is big against a week and tiny against five years); the two constants that control it are at the top of that file. It is also part of the overview prompt.

## Layout

```
main/
  app.py                  wiring only: settings, logging, middleware, handlers, routers
  api/                    everything URL related, one folder per tab (mirrors the frontend api/)
    api_routes.py         the central registry of every path
    shared/               health, model list, request fields used by several tabs
    analysis/ forecast/ savings/ savings_monthly/
                          router + request schema (+ the live stream for analysis)
  core/                   generic infrastructure, nothing tab specific
    config/               settings.py: every setting, read once; env_file_loader.py reads Backend/.env
    errors/               application_errors.py (all expected failures) and
                          exception_handlers.py (the one global handler)
    responses/            api_response.py: the standard response format
    logging/              systemlog.txt, request logging middleware, audit database
    llm/                  llm_gateway.py (the single door to the model),
                          the overview service, prompts, prompt_templates.py (the
                          template engine), parser, grounding check,
                          pipelines/ (provider code: Ollama)
  services/               the work, one folder per tab plus shared/
    shared/               market data, conversion, retail pricing, cache, artifact helpers
    analysis/ forecast/ savings/ savings_monthly/
                          calculations, artifacts (files), overview facts, the service,
                          prompt_templates/ (the text template for that tab)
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

* `logs/systemlog.txt`: operational log (rotating, 5 MB x 5 files). Every request writes an `INPUT` line (method, path, sanitized inputs) before any work and a `RESPONSE` line with status and duration. Every line carries `req=<requestId>`, which is also returned as the `X-Request-ID` header. Secrets in inputs are redacted.
* `logs/auditlog.sqlite3`: one row per request (route, inputs, status, duration, client), queryable later. Failures to write never affect a request.

## Settings: the .env file

Everything tunable lives in `Backend/.env`, one documented `NAME=value` per line: the model's timeout, context window, answer length, temperature and keep-alive, the prompt budget, market cache time, CORS origins, request size limit and logging. Edit, save, restart.

Real environment variables win over the file, and the file wins over the built-in defaults. A missing or invalid value falls back to its default with a warning in the system log. `GOLDINFO_ENV_FILE` points to a different file. Keep `GOLDINFO_MODEL_TIMEOUT_SECONDS` below the frontend wait (`VITE_REQUEST_TIMEOUT_MS` in `Frontend/.env`, 330000 by default).

## Adding an overview to a new tab

1. In the tab's `services/<tab>/` folder write `prompt_templates/<tab>_overview.txt`, the briefing with placeholders.
2. Write `<tab>_overview.py`: a function that selects and rounds the final numbers into facts per view, and one that fills the template into an `OverviewSubject`.
3. After the tab's processing, call `generate_ai_overview(subject, facts_by_view, model_id, enabled=ai_overview_enabled)` and put `overview.to_dict()` in the result as `ai_overview`.
4. Add `model` and `ai_overview_enabled` to the request schema using `model_id_field()` and `ai_overview_enabled_field()`.
