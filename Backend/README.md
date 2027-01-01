# Backend

A FastAPI service that holds all the logic of Gold Trends. It downloads price history, calculates every statistic, finds news for price moves, and optionally asks a local Ollama model to summarize the finished numbers. It has no database.

## 1. Run and test

| Task | Command (from `Backend/`) |
| --- | --- |
| Install | `pip install -r requirements.txt` |
| Run for development | `python -m uvicorn main.app:app --reload` |
| Test | `pip install -r requirements-dev.txt` then `python -m pytest` |

## 2. What happens at startup

1. Settings are read from the environment and `.env`.
2. Logging starts, and the run slots and rate limits are set.
3. A background thread deletes expired price files, then downloads every period the screens offer. The server answers requests meanwhile.
4. The thread then cleans up once every 24 hours until the server stops.

## 3. Documentation

| Document | Covers |
| --- | --- |
| [Architecture](docs/architecture.md) | Layers, request pipeline, threads, extending |
| [APIs](docs/api.md) | Every endpoint, field, response and stream event |
| [Input validation](docs/input-validation.md) | What is accepted and refused |
| [Features and calculations](docs/features.md) | Every formula and rule |
| [Data and artifacts](docs/artifacts.md) | Sources, conversion, saved copies, downloads |
| [LLM](docs/llm.md) | Models, prompts, templates, kill switch |
| [Logging](docs/logging.md) | What is recorded and how to read it |
| [Security](docs/security.md) | Limits, proxies, protections, known gaps |
| [Configuration](docs/configuration.md) | Every setting |
| [Code reference](docs/reference/code.md) | Every module, class, function and constant |
| [Messages reference](docs/reference/messages.md) | Every progress and error message |
| [Response reference](docs/reference/responses.md) | Every field each endpoint returns |
| [Test reference](docs/reference/tests.md) | What the tests check |
