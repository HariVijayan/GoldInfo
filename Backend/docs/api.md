# APIs

## Contents

1. [Endpoints](#1-endpoints)
2. [Request fields](#2-request-fields)
3. [Response format](#3-response-format)
4. [What each feature returns](#4-what-each-feature-returns)
5. [Live stream](#5-live-stream)
6. [Status codes and errors](#6-status-codes-and-errors)

## 1. Endpoints

| Method | Path | Purpose | Limit class |
| --- | --- | --- | --- |
| GET | `/api/health` | The server is up | Lookup |
| GET | `/api/models` | Installed models, default, whether AI is enabled | Lookup |
| GET | `/api/savings/data-range` | First and last usable date | Lookup |
| POST | `/api/analyze`, `/api/analyze/stream` | Price analysis | Run |
| POST | `/api/trend`, `/api/trend/stream` | Trend analysis | Run |
| POST | `/api/forecast`, `/api/forecast/stream` | Forecast | Run |
| POST | `/api/savings`, `/api/savings/stream` | Lump-sum comparison | Run |
| POST | `/api/savings/monthly`, `/api/savings/monthly/stream` | Monthly comparison | Run |

The `/stream` form does the same work and reports as it goes. The frontend uses the streams.

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"period":"1y","retail_charge_pct":15,"ai_overview_enabled":false}'
```

## 2. Request fields

Fields on **every POST**:

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `ai_overview_enabled` | boolean | true | false skips the model entirely |
| `model` | text or null | server default | Up to 100 characters: letters, digits, `. _ : / @ -` |

Unknown fields are refused. `period` values are `5d 1mo 3mo 6mo 1y 2y 5y 10y ytd max`.

### 2.1 Analyze

| Field | Required | Range | Default |
| --- | --- | --- | --- |
| `period` | yes | a period value | |
| `retail_charge_pct` | no | 0 to 100 | 15 |

### 2.2 Trend

| Field | Required | Range | Default |
| --- | --- | --- | --- |
| `period` | one of period or dates | a period value | |
| `start_date`, `end_date` | one of period or dates | `YYYY-MM-DD`, start before end | open ended |
| `spike_threshold_pct`, `fall_threshold_pct` | no | 0.5 to 50 | 3 |
| `selection` | no | `largest`, `latest`, `earliest` | `largest` |
| `limit` | no | 1 to 25, applied to spikes and falls separately | 10 |

### 2.3 Forecast (body optional)

| Field | Range | Default |
| --- | --- | --- |
| `horizon_weeks` | whole number, 1 to 104 | 52 |
| `frequency` | `weekly`, `daily` | `weekly` (the screen preselects daily) |
| `retail_charge_pct` | 0 to 100 | 15 |

### 2.4 Savings (body optional)

| Field | Range | Default |
| --- | --- | --- |
| `start_date` | date or null | oldest available |
| `gold_grams` | above 0, up to 1,000,000 | 1 |
| `inr_savings_amount` | above 0, up to 10^12, or null | the cost of the gold |
| `annual_interest_rate_pct` | 0 to 50 | 6.5 |
| `compounding` | `simple`, `monthly`, `quarterly`, `half_yearly`, `yearly` | `quarterly` |
| `retail_charge_pct` | 0 to 100 | 15 |

### 2.5 Monthly savings (body optional)

| Field | Range | Default |
| --- | --- | --- |
| `start_date` | date or null | oldest available |
| `monthly_investment_inr` | above 0, up to 1,000,000,000 | 5000 |
| `annual_interest_rate_pct` | 0 to 50 | 6.5 |
| `compounding` | as above | `quarterly` |
| `buy_rule` | `lowest_in_window`, `first_trading_day` | `lowest_in_window` |
| `retail_charge_pct` | 0 to 100 | 15 |

## 3. Response format

Every JSON response, success or failure, has the same shape:

```json
{
  "success": true,
  "responseDetails": {
    "message": "Forecast generated successfully.",
    "code": "FORECAST_GENERATED",
    "requestId": "b41d3abef566...",
    "timestamp": "2026-12-31T10:00:00+00:00"
  },
  "otherData": {},
  "errors": []
}
```

On failure `success` is false, `errors` holds `code`, `message` and sometimes `field`, and `otherData.metadata` holds any files made before the failure.

## 4. What each feature returns

All results include `run_id`, `generated_at`, `request` (the inputs used), `ai_overview` and `metadata` (`file_count`, `files`).

| Feature | Other main keys in `otherData` |
| --- | --- |
| Analyze | `analysis`, `buying_signal`, `processed_data`, `retail` (same three for the retail view) |
| Trend | `spikes`, `falls` (each with `articles`, `news_status`, `articles_scanned`) |
| Forecast | `data_summary`, `forecast` (points and end of horizon), `history`, `retail`, `model` (details and backtest), `warnings` |
| Savings | `data_range`, `views.original`, `views.retail`, `warnings` |
| Monthly | `data_range`, `views.original`, `views.retail`, `warnings` |
| Models | `models`, `default_model_id`, `providers`, `warnings`, `ai_overview_enabled` |

`ai_overview` holds `status`, `message`, `reason_code`, `model`, `provider`, `views` (text per view), `duration_seconds` and `grounding` (figures checked and any not found in the statistics).

Each file in `metadata.files` holds `filename`, `media_type`, `description`, `row_count` and the full text `content`.

## 5. Live stream

The response is `text/event-stream`.

| Event | Data | When |
| --- | --- | --- |
| `status` | `type`, `message`, `timestamp` | Each step |
| `artifact` | one file | As soon as it exists |
| `final` | the success response | Once, at the end |
| `error` | the error response | Instead of `final` |
| comment `: keep-alive` | none | After 15 silent seconds, so proxies keep the connection |

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: POST /api/forecast/stream
    alt refused before starting
        S-->>C: 400 / 429 JSON response
    else accepted
        S-->>C: 200, stream opens
        loop while working
            S-->>C: status / artifact / keep-alive
        end
        alt success
            S-->>C: final
        else failure
            S-->>C: error
        end
    end
```

Once a stream has started the HTTP status is 200, so the last event tells the outcome. A disconnect does not stop the run; its slot is freed when the work ends.

## 6. Status codes and errors

| Status | When | Example codes |
| --- | --- | --- |
| 200 | Success, or a stream that started | |
| 400 | Input refused | validation error with `field` |
| 404, 405 | Unknown path or method | |
| 413 | Body over 4096 bytes | |
| 429 | Caller limit, or server full | `RATE_LIMITED` (with `Retry-After`), `SERVER_BUSY` |
| 500 | Processing failure or bug | details only in the log |
| 502 | Prices could not be downloaded | |

Expected failures are subclasses of `ApplicationError`, each with its own status and code. Anything else is answered with a generic 500 that quotes the request id.
