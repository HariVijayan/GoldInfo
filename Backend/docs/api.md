# APIs

## Endpoints

| Method and path | Purpose |
| --- | --- |
| `GET /api/health` | The server is up |
| `GET /api/models` | Installed models, the default, and `ai_overview_enabled` |
| `POST /api/analyze` | Price analysis |
| `POST /api/trend` | Trend analysis |
| `POST /api/forecast` | Forecast |
| `GET /api/savings/data-range` | First and last date a comparison can use |
| `POST /api/savings` | Lump-sum savings comparison |
| `POST /api/savings/monthly` | Monthly savings comparison |

Every POST endpoint also has a `/stream` form. The frontend uses the streams.

## Request fields

| Endpoint | Fields (required in bold) |
| --- | --- |
| analyze | **period**, retail_charge_pct |
| trend | period, or start_date / end_date; spike_threshold_pct, fall_threshold_pct (0.5 to 50); selection (`largest`, `latest`, `earliest`); limit (1 to 25, for spikes and falls separately) |
| forecast | horizon_weeks (1 to 104), frequency (`weekly`, `daily`), retail_charge_pct |
| savings | start_date, gold_grams, inr_savings_amount, annual_interest_rate_pct, compounding, retail_charge_pct |
| savings/monthly | start_date, monthly_investment_inr, annual_interest_rate_pct, compounding, buy_rule, retail_charge_pct |

All POST endpoints also accept `model` and `ai_overview_enabled`. Periods: `5d 1mo 3mo 6mo 1y 2y 5y 10y ytd max`. Exact limits and defaults are in `request_rules.py` and the services.

## Response format

```json
{
  "success": true,
  "responseDetails": { "message": "...", "code": "FORECAST_GENERATED", "requestId": "...", "timestamp": "..." },
  "otherData": {},
  "errors": []
}
```

On failure `success` is false, `errors` lists `code`, `message` and sometimes `field`, and `otherData.metadata` holds any files produced before the failure.

## Live stream

Server-sent events: `status` (one per step), `artifact` (each file), then `final` (the success response) or `error` (the error response). Once a stream has started its HTTP status is 200, so read the last event for the outcome. A run continues to the end even if the caller disconnects.

## Status codes

| Status | Meaning |
| --- | --- |
| 400 | Input not accepted |
| 404, 405 | Unknown path or method |
| 413 | Body over 4096 bytes |
| 429 | `RATE_LIMITED` (per caller, with `Retry-After`) or `SERVER_BUSY` (all run slots taken) |
| 500 | Processing failure or bug; details are only in the log |
| 502 | Market data could not be downloaded |

`ApplicationError` and its subclasses (`core/errors/application_errors.py`) carry the status and code. Anything else becomes a generic 500 with the request id.
