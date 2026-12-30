# API client

- `api/apiRoutes.ts` mirrors the backend's paths and validates `VITE_API_BASE_URL`.
- `api/httpClient.ts` sends requests with a timeout and cancellation; `apiEnvelope.ts` reads the standard response.
- `api/shared/runStream.ts` runs a feature over server-sent events: progress steps, files, then the result or an error.
- `apiGuards.ts` checks that a response has the expected shape before it is used.

Refusals such as 429 (too many requests, or server busy) are shown with the server's message.

Every request says `ai_overview_enabled` and, when on, the chosen `model` (`aiOverviewRequest.ts`).
