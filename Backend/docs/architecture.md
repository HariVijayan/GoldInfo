# Architecture

## Layout

```
main/
  app.py          wiring only: settings, logging, middleware, error handlers, routers
  api/            URL layer
    api_routes.py   every path, in one place (mirrored in Frontend/src/api/apiRoutes.ts)
    validation/     input checks that run before any endpoint
    shared/         health and model list, request fields, live event stream
    <feature>/      one router per feature
  core/           infrastructure with no feature knowledge
    config/         settings, read once
    errors/         expected failures and the one global handler
    responses/      the standard response format
    logging/        system log, request logging
    security/       rate limit, run slots
    llm/            the only way to reach a model
  services/       the work
    shared/         market data, saved copies, conversion, retail pricing, files, progress
    <feature>/      calculations, files, overview facts, service, prompt template
test/             mirrors main/: one test_<name>.py for every code file
  live_smoke/       manual scripts against a running server
```

Features: `analysis`, `trend`, `forecast`, `savings`, `savings_monthly`.

## Request flow

```
request
  -> CORS
  -> request logging: request id, body size limit (4096 bytes), security headers
  -> rate limit
  -> input validation
  -> router: takes a run slot
  -> service: load market data, calculate ALL statistics, report each step
  -> AI Overview, only if enabled and a model is reachable
  -> response
```

The model is checked only after the statistics exist, so it can never stop a result being returned.

## Adding a feature

1. Add its paths to `api/api_routes.py` and its accepted keys to `api/validation/request_rules.py`.
2. Add `services/<name>/` with calculations and a service, and `api/<name>/<name>_router.py` with a plain and a stream endpoint. Take a run slot in both, as the existing routers do.
3. For an overview: add `prompt_templates/<name>_overview.txt` and `<name>_overview.py`, then call `generate_ai_overview` and return it as `ai_overview`.
4. Add a test file for each new code file. `test/test_structure_mirror.py` fails otherwise.
5. If you add or reword a progress or error message, update the frontend translations.
