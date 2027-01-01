# API client

## 1. Where the backend is

`http://127.0.0.1:8000`, unless `VITE_API_BASE_URL` says otherwise. The value must be a plain `http(s)` address without credentials. The backend must allow the page's address in `APP_CORS_ORIGINS`. All paths are in `api/apiRoutes.ts` and mirror the backend.

## 2. Files

| File | Role |
| --- | --- |
| `apiRoutes.ts` | Base address and paths |
| `httpClient.ts` | Fetch with timeout and cancel; no cookies, no cache, no referrer |
| `apiEnvelope.ts` | Reads the standard response |
| `apiGuards.ts` | Checks shapes before use |
| `apiErrors.ts` | The error type |
| `shared/runStream.ts` | Runs a feature over the stream |
| `shared/serverSentEvents.ts` | Splits the stream into events; ignores keep-alive comments |
| `shared/aiOverviewRequest.ts` | Adds the model choice to requests |
| `shared/modelCatalogApi.ts` | Model list |

## 3. A run

```mermaid
sequenceDiagram
    participant H as use*Run
    participant R as runStream
    participant B as Backend
    H->>R: route, inputs, cancel signal
    R->>B: POST .../stream
    B-->>R: status
    R-->>H: progress step
    B-->>R: artifact
    R-->>H: file
    B-->>R: final or error
    R-->>H: checked result, or an error
```

## 4. Time limits

| Request | Limit |
| --- | --- |
| Lookups | 15 seconds |
| Runs and streams | 15 minutes (`VITE_REQUEST_TIMEOUT_MS`, at least 5 seconds) |

Refusals such as 429 are shown with the server's own message, translated.
