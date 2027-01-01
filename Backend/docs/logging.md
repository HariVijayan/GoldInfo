# Logging

## 1. Where

| Item | Value |
| --- | --- |
| File | `logs/systemlog.txt`, also printed to the console |
| Rotation | At 5 MB, 5 old files kept |
| Level | `APP_LOG_LEVEL`, default `INFO` |

## 2. What

| Recorded | Never recorded |
| --- | --- |
| Method, path and inputs of every request | IP addresses |
| Status and time taken | Cookies or tracking data |
| Downloads, saved data use, cleanup | Response bodies |
| Model checks and calls, unverified figures | |
| Refused requests and failures with stack traces | |

| Line starts | Meaning |
| --- | --- |
| `INPUT` | What was asked |
| `RESPONSE` | Status and duration |

Each line carries `req=<id>`, which the caller receives as `X-Request-ID`. To trace a problem, search the log for that id.

## 3. Keeping inputs safe

| Rule | Value |
| --- | --- |
| Keys that look secret (password, token, key and so on) | Redacted |
| Long text | Cut at 500 characters |
| Long lists | Cut at 50 items |
| Deep nesting | Cut at 6 levels |

`APP_LOG_LEVEL=DEBUG` also writes full prompts and answers.

Uvicorn's own access log prints addresses, so the app switches it off.
