# Deployment

What a container or server needs.

- **Start command:** `python -m uvicorn main.app:app --host 0.0.0.0 --port 8000 --no-access-log` (one worker, no `--reload`).
- **CORS:** set `APP_CORS_ORIGINS` to the exact address the frontend is opened at, such as `http://<server-ip>:8080`.
- **Frontend address:** `VITE_API_BASE_URL` must be the backend as the visitor's browser sees it, not a container name. It is set when the frontend is built.
- **AI Overview:** set `APP_AI_OVERVIEW_ENABLED=false` if there is no Ollama. Otherwise set `OLLAMA_HOST`; `127.0.0.1` inside a container is the container itself.
- **Writable folders:** `artifacts/` and `logs/`. Mount them as volumes to keep them across restarts.
- **Outbound access:** Yahoo Finance and Google News.
- **Health check:** `GET /api/health`.
- **Exposure:** read the known limits in [security](security.md).
