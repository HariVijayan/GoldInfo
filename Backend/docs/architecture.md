# Architecture

## 1. Layers

```mermaid
flowchart TB
    app["app.py<br/>wiring only"] --> api
    subgraph api["api/ : the URL layer"]
        V["validation/"]
        R["feature routers"]
        SH["shared/: health, models, stream"]
    end
    subgraph services["services/ : the work"]
        F["analysis, trend, forecast,<br/>savings, savings_monthly"]
        C["shared/: market data, store, conversion,<br/>retail pricing, files, progress"]
    end
    subgraph core["core/ : infrastructure"]
        CF["config, errors, responses,<br/>logging, security"]
        LLM["llm/"]
    end
    api --> services --> core
    F --> C
    F --> LLM
```

| Layer | May use | Must not |
| --- | --- | --- |
| `api/` | services, core | Calculate anything |
| `services/` | services/shared, core | Know about HTTP requests |
| `core/` | core | Know about any feature (the one exception: settings names defaults used by features) |

## 2. Folder by folder

| Path | Responsibility |
| --- | --- |
| `main/app.py` | Builds the application: logging, limits, middleware, error handlers, routers, startup and shutdown |
| `main/api/api_routes.py` | Every path, in one place. Mirrored by the frontend's `apiRoutes.ts` |
| `main/api/validation/` | Checks that run before any endpoint |
| `main/api/shared/` | Health and model list, shared request fields, the live stream |
| `main/api/<feature>/` | One router: a plain and a stream endpoint |
| `main/core/config/` | Settings, read once |
| `main/core/errors/` | Error classes and the single handler |
| `main/core/responses/` | The response format |
| `main/core/logging/` | System log and request logging |
| `main/core/security/` | Rate limit and run slots |
| `main/core/llm/` | The only way to reach a model |
| `main/services/shared/` | Downloads, saved copies, conversion, retail pricing, data files, progress events |
| `main/services/<feature>/` | Calculations, service, files, overview facts, prompt template |
| `test/` | One `test_<name>.py` per code file, checked by `test_structure_mirror.py` |
| `test/live_smoke/` | Manual scripts against a running server |

## 3. Request pipeline

```mermaid
flowchart TD
    A[Request] --> B[CORS]
    B --> C["Request logging<br/>request id, 4096 byte limit, security headers"]
    C --> D{Rate limit}
    D -- over --> X429[429 RATE_LIMITED]
    D --> E{Input valid?}
    E -- no --> X400[400]
    E --> F{Free run slot?}
    F -- no --> Y429[429 SERVER_BUSY]
    F --> G[Service]
    G --> H[Response]
```

Run slots apply only to POST runs. Lookups skip that step.

## 4. Threads

| Thread | Does |
| --- | --- |
| Event loop | Accepts requests, writes streams |
| Worker threads | Run the services (the work is CPU and blocking network) |
| `market-data-maintenance` | Startup warm-up and daily cleanup |
| Small pools inside a run | Original and retail statistics together; news for up to 4 trend periods at once |

Shared state is protected: one lock per period for saved data, one lock for downloads (some yfinance releases are not thread safe), one for run slots.

## 5. Progress reporting

Services report steps through `RunProgress.emit(type, message)`. Types are `START`, `STEP`, `SUCCESS`, `INFO`, `MODEL`, `WARNING` and `ARTIFACT`. The stream sends them live; the plain endpoints only log them. **Messages are translated by the frontend, so changing one means updating the translation files.**

## 6. Adding a feature

1. Add paths to `api/api_routes.py` and accepted keys to `api/validation/request_rules.py`.
2. Add `services/<name>/` and `api/<name>/<name>_router.py`. Take a run slot in both endpoints.
3. For an overview: add `prompt_templates/<name>_overview.txt` and `<name>_overview.py`, call `generate_ai_overview`, return it as `ai_overview`.
4. Add a test file for each new code file.
5. Mirror the paths in the frontend and add translations for new messages.
