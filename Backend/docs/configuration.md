# Configuration

## 1. Where values come from

Environment variables win over `Backend/.env`, which wins over built-in defaults. An invalid value falls back to the default, usually with a warning. `APP_ENV_FILE` names a different file. Restart after a change.

## 2. All settings

### 2.1 General and AI

| Setting | Default | Meaning |
| --- | --- | --- |
| `APP_PROJECT_NAME` | Gold Trends | Name in titles, reports, prompts |
| `APP_AI_OVERVIEW_ENABLED` | true | Kill switch. Only `true`, `1`, `yes`, `on` (or unset) keep it on |
| `APP_DEFAULT_MODEL` | qwen2.5:1.5b | Model when none is chosen |
| `APP_MODEL_TIMEOUT_SECONDS` | 300 | Longest wait for the model |
| `APP_MODEL_CONTEXT_TOKENS` | 8192 | Context window |
| `APP_MODEL_MAX_OUTPUT_TOKENS` | 800 | Longest answer |
| `APP_MODEL_TEMPERATURE` | 0.2 | 0 to 2 |
| `APP_MODEL_KEEP_ALIVE` | 30m | Time the model stays loaded |
| `OLLAMA_HOST` | http://127.0.0.1:11434 | Read by the Ollama client |

### 2.2 Features

| Setting | Default | Meaning |
| --- | --- | --- |
| `APP_BUYING_SIGNAL_BEST_PCT`, `_GOOD_PCT` | 10, 3 | Cheaper-by thresholds |
| `APP_BUYING_SIGNAL_BAD_PCT`, `_TERRIBLE_PCT` | 3, 10 | Pricier-by thresholds (inconsistent values: defaults used) |
| `APP_TREND_DEFAULT_SPIKE_PCT`, `_FALL_PCT` | 3 | Threshold when none is given |
| `APP_TREND_ROLLING_WINDOW` | 3 | Smoothing sessions |
| `APP_TREND_REVERSAL_RATIO` | 0.35 | Share of the threshold that ends a trend |
| `APP_TREND_RELEVANCE_THRESHOLD` | 0.50 | Lowest headline score shown |
| `APP_TREND_DEFAULT_LIMIT` | 10 | Spikes and falls shown |
| `APP_NEWS_TIMEOUT_SECONDS` | 10 | News wait |

### 2.3 Data

| Setting | Default | Meaning |
| --- | --- | --- |
| `APP_MARKET_ARTIFACT_MAX_AGE_SECONDS` | 86400 | How long saved prices are used |
| `APP_ARTIFACT_CLEANUP_INTERVAL_SECONDS` | 86400 | Cleanup interval (at most 7 days) |
| `APP_MARKET_WARMUP_ENABLED` | true | Download all periods at startup |
| `APP_ARTIFACTS_DIRECTORY` | Backend/artifacts | Folder |

### 2.4 Access and limits

| Setting | Default | Meaning |
| --- | --- | --- |
| `APP_CORS_ORIGINS` | http://localhost:5173, http://127.0.0.1:5173 | Other web addresses allowed to call the API |
| `APP_RATE_LIMIT_RUNS_PER_MINUTE` | 30 | Per caller |
| `APP_RATE_LIMIT_LOOKUPS_PER_MINUTE` | 120 | Per caller |
| `APP_MAX_CONCURRENT_RUNS` | 4 | All callers |
| `APP_API_DOCS_ENABLED` | false | Serve `/docs` |

### 2.5 Logging

| Setting | Default |
| --- | --- |
| `APP_LOG_DIRECTORY` | Backend/logs |
| `APP_LOG_LEVEL` | INFO |
| `APP_LOG_MAX_BYTES` | 5242880 |
| `APP_LOG_BACKUP_COUNT` | 5 |

Fixed in code (not settings): request body limit 4096 bytes, default retail charge 15%.
