# Gold Trends

Gold prices in rupees: historical analysis with a buying signal, savings comparisons and a forecast, each with an optional AI-written overview from a local model.

```
Backend/    FastAPI service: downloads the prices, calculates every statistic, writes the AI Overview  (see Backend/README.md)
Frontend/   React app: fetches, labels and draws                                                       (see Frontend/README.md)
```

## Run

Needs Python 3 and Node.js. Start each half in its own terminal.

```
cd Backend
pip install -r requirements.txt
python -m uvicorn main.app:app --reload
```

```
cd Frontend
npm ci
npm run dev
```

The backend listens on http://127.0.0.1:8000 and the frontend on http://localhost:5173.

The AI Overview needs [Ollama](https://ollama.com) running locally with a model pulled (default `qwen2.5:1.5b`). It is optional: without it every tab still shows its full statistics, and the header dropdown can turn the overview off.

## Settings files

| File | Holds |
| --- | --- |
| `Backend/.env` | project name, model tuning, buying signal defaults, logging, limits |
| `Frontend/.env` | project name, backend address, request timeout |

Rename the project by changing `APP_PROJECT_NAME` in `Backend/.env` and `VITE_PROJECT_NAME` in `Frontend/.env`.
