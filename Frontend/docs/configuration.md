# Configuration

## 1. Build settings (`Frontend/.env`)

Built into the app, so rebuild after a change. **Never put a secret here.**

| Variable | Default | Meaning |
| --- | --- | --- |
| `VITE_PROJECT_NAME` | Gold Trends | Name on screen |
| `VITE_API_BASE_URL` | http://127.0.0.1:8000 | The backend; see [API client](api-client.md#1-where-the-backend-is) |
| `VITE_REQUEST_TIMEOUT_MS` | 900000 | Longest wait for a run |

## 2. Package list

`requirements.txt` lists installed package versions. After changing packages run `node scripts/generate-requirements.mjs`; with `--check` it reports when out of date.
