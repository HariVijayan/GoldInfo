# Frontend

The React app of Gold Trends (TypeScript, Vite, Recharts). It collects your choices, calls the backend and draws the results. **Every statistic is calculated by the backend**; the browser formats, charts and translates.

## 1. Run and build

Needs Node.js 22.12 or newer. Start the [backend](../Backend/README.md) first.

| Command | Does |
| --- | --- |
| `npm ci` | Install |
| `npm run dev` | Development server, http://localhost:5173, talking to port 8000 |
| `npm run build` | Type check and build into `dist/` |
| `npm run preview` | Serve the build on port 4173 (add that address to the backend's `APP_CORS_ORIGINS`) |
| `npm run lint` | Lint |

## 2. The screen

```
┌ Header: title · theme · language · AI model · retail charge · Original/Retail ┐
│ Price view notice                                                            │
│ Tabs: Price Analysis | Trend | Savings (Monthly) | Savings (Lumpsum) | Forecast
│ Procedure  →  Inputs  →  Progress  →  AI Overview  →  Results  →  Files       │
└ Footer                                                                        ┘
```

On small screens the header is pinned and the settings move into a side drawer.

## 3. Documentation

| Document | Covers |
| --- | --- |
| [Architecture](docs/architecture.md) | Folders, data flow, state, error handling |
| [Features](docs/features.md) | Every tab, control and chart |
| [API client](docs/api-client.md) | Addresses, requests, streaming, errors |
| [Translations](docs/translations.md) | Languages and how to add one |
| [Styling and layout](docs/styling.md) | Themes, fonts, screen sizes |
| [Privacy and security](docs/security.md) | What the browser stores, protections |
| [Configuration](docs/configuration.md) | Settings and build |
| [Code reference](docs/reference/code.md) | Every source file and what it exports |
