# Configuration

Copy `.env.example` to `.env`. Values are built into the app, so rebuild after a change. Never put a secret here: every visitor can read them.

| Variable | Default | Meaning |
| --- | --- | --- |
| `VITE_PROJECT_NAME` | Gold Trends | Name on screen |
| `VITE_API_BASE_URL` | http://127.0.0.1:8000 | The backend, as the visitor's browser reaches it |
| `VITE_REQUEST_TIMEOUT_MS` | 900000 | Longest wait for a run |

`.env` is not committed, so a fresh clone or container build uses the defaults unless the values are provided.

`requirements.txt` lists the installed package versions. After changing packages run `node scripts/generate-requirements.mjs`; `--check` reports when it is out of date.
