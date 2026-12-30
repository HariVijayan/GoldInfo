# Logging

One log, `logs/systemlog.txt`, also printed to the console. It rotates at 5 MB and keeps 5 old files.

Every line has `req=<id>`, returned to the caller as `X-Request-ID`.

| Recorded | Not recorded |
| --- | --- |
| Method, path and inputs of each request (`INPUT`) | IP addresses |
| Status and duration (`RESPONSE`) | Cookies or tracking data |
| Failures with stack traces, model calls, data downloads | Response contents |

Secret-looking keys are redacted and long values shortened. Uvicorn's access log is switched off because it prints addresses. `APP_LOG_LEVEL=DEBUG` also logs full prompts and answers, so keep `INFO` in production.

A reverse proxy or cloud service in front of the app keeps its own logs, which may include addresses.
