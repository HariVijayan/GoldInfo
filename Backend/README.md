# Backend

A FastAPI service. It downloads gold and USD/INR history from Yahoo Finance, calculates every statistic in Python, and optionally asks a local Ollama model to summarize the finished numbers.

## Run

Needs Python 3.12 or newer. From this folder:

```
pip install -r requirements.txt
python -m uvicorn main.app:app --reload
```

The server listens on http://127.0.0.1:8000. Settings are in `.env`. The AI Overview needs [Ollama](https://ollama.com) with a model pulled (default `qwen2.5:1.5b`) and is optional.

Tests: `pip install -r requirements-dev.txt`, then `python -m pytest`.

## Documentation

| Document | Covers |
| --- | --- |
| [Architecture](docs/architecture.md) | Folder layout, request flow, adding a feature |
| [APIs](docs/api.md) | Endpoints, request fields, response format, live stream, errors |
| [Input validation](docs/input-validation.md) | What a request may contain |
| [Features](docs/features.md) | How each calculation works |
| [Market data and artifacts](docs/artifacts.md) | Downloads, the saved copies, downloadable files |
| [LLM](docs/llm.md) | Prompts, the model, the kill switch |
| [Logging](docs/logging.md) | What is and is not recorded |
| [Security](docs/security.md) | Rate limits, proxies, other protections, known limits |
| [Configuration](docs/configuration.md) | Every setting |
| [Deployment](docs/deployment.md) | What a container or server needs |
