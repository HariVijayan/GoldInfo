# Gold Trends

Gold prices in rupees: historical analysis with a buying signal, savings comparisons and a forecast, each with an optional AI-written overview from a local model.

```
Backend/    FastAPI service: downloads the prices, calculates every statistic, writes the AI Overview  (see Backend/README.md)
Frontend/   React app: fetches, labels and draws                                                       (see Frontend/README.md)
```

## Quick start

```
./start.sh
```

It creates the backend's Python virtual environment, installs the backend requirements (`pip`) and the frontend's exact package versions (`npm ci`), starts the backend (`python -m uvicorn main.app:app --reload`) and the frontend (`npm run dev`), waits until both answer, and prints the addresses. Later starts skip the installs when the requirement files have not changed.

The AI Overview needs [Ollama](https://ollama.com) running locally with a model pulled (default `qwen2.5:1.5b`). It is optional: without it every tab still shows its full statistics, and the header dropdown can turn the overview off.

## The scripts

| Script | What it does |
| --- | --- |
| `./start.sh` | Installs what is needed and starts both. Already-running parts are left alone. `--skip-install`, `--force-install`, `--no-backend`, `--no-frontend`, `--follow` (live logs), `--status`. |
| `./stop.sh` | Stops both (the whole process tree). `--force` also ends any other process holding their ports. |
| `./restart.sh` | Stop, then start. Takes the options of `start.sh`. |

Everything adjustable is in `app.conf`, with the folders at the top: the backend and frontend folders, the run folder (process ids and logs in `.run/`), the virtual environment, ports, the exact commands, timeouts, and the minimum Python and Node versions. `app-common.sh` holds the shared helpers. The scripts need bash (on Windows: Git Bash or WSL). If they are not executable, run `chmod +x *.sh` or call them as `bash start.sh`.

## Settings files

| File | Holds |
| --- | --- |
| `Backend/.env` | project name, model tuning, buying signal defaults, logging, limits |
| `Frontend/.env` | project name, backend address, request timeout |
| `app.conf` | how the scripts start and stop everything |

Rename the project by changing `APP_PROJECT_NAME` in `Backend/.env` and `VITE_PROJECT_NAME` in `Frontend/.env`.
