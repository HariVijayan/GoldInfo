# Configuration

Values come from environment variables, then `.env`, then the defaults. An invalid value falls back to its default. `APP_ENV_FILE` points to another file. Restart after a change.

| Setting | Default | Meaning |
| --- | --- | --- |
| `APP_PROJECT_NAME` | Gold Trends | Name in titles and reports |
| `APP_AI_OVERVIEW_ENABLED` | true | Kill switch for the AI Overview |
| `APP_DEFAULT_MODEL` | qwen2.5:1.5b | Model when none is chosen |
| `APP_MODEL_TIMEOUT_SECONDS` | 300 | Keep below the frontend's wait |
| `APP_MODEL_CONTEXT_TOKENS` | 8192 | Context window |
| `APP_MODEL_MAX_OUTPUT_TOKENS` | 800 | Longest answer |
| `APP_MODEL_TEMPERATURE` | 0.2 | 0 to 2 |
| `APP_MODEL_KEEP_ALIVE` | 30m | How long Ollama keeps the model loaded |
| `OLLAMA_HOST` | http://127.0.0.1:11434 | Where Ollama runs |
| `APP_BUYING_SIGNAL_{BEST,GOOD,BAD,TERRIBLE}_PCT` | 10, 3, 3, 10 | Buying signal labels |
| `APP_TREND_DEFAULT_{SPIKE,FALL}_PCT` | 3 | Threshold when none is given |
| `APP_TREND_ROLLING_WINDOW` | 3 | Sessions in the rolling average |
| `APP_TREND_REVERSAL_RATIO` | 0.35 | Turn that ends a trend |
| `APP_TREND_RELEVANCE_THRESHOLD` | 0.50 | Lowest headline score shown |
| `APP_TREND_DEFAULT_LIMIT` | 10 | Spikes and falls shown |
| `APP_NEWS_TIMEOUT_SECONDS` | 10 | News search wait |
| `APP_MARKET_ARTIFACT_MAX_AGE_SECONDS` | 86400 | How long saved data is used |
| `APP_ARTIFACT_CLEANUP_INTERVAL_SECONDS` | 86400 | Cleanup interval |
| `APP_MARKET_WARMUP_ENABLED` | true | Fetch all periods at startup |
| `APP_ARTIFACTS_DIRECTORY` | Backend/artifacts | Saved data folder |
| `APP_CORS_ORIGINS` | localhost:5173 | Web addresses allowed to call the API |
| `APP_RATE_LIMIT_RUNS_PER_MINUTE` | 30 | Per caller |
| `APP_RATE_LIMIT_LOOKUPS_PER_MINUTE` | 120 | Per caller |
| `APP_MAX_CONCURRENT_RUNS` | 4 | All callers |
| `APP_TRUSTED_PROXY_IPS` | none | Proxies whose `X-Forwarded-For` is believed |
| `APP_API_DOCS_ENABLED` | false | Serve `/docs` |
| `APP_LOG_DIRECTORY` | Backend/logs | Log folder |
| `APP_LOG_LEVEL` | INFO | DEBUG to CRITICAL |
| `APP_LOG_MAX_BYTES` / `APP_LOG_BACKUP_COUNT` | 5 MB / 5 | Rotation |
