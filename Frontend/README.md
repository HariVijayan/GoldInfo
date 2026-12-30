# Frontend

React, TypeScript and Vite. It collects inputs, calls the backend and draws the results. Every statistic is calculated by the backend.

## Run

Needs Node.js 22.12 or newer. Start the [backend](../Backend/README.md) first, then from this folder:

```
npm ci
npm run dev     # http://localhost:5173
npm run build   # type check and production build into dist/
npm run lint
```

## Documentation

| Document | Covers |
| --- | --- |
| [Architecture](docs/architecture.md) | Folder layout, how a tab works |
| [API client](docs/api-client.md) | Requests, the live stream, errors |
| [Features](docs/features.md) | The tabs and their sections |
| [Translations](docs/translations.md) | English, Tamil and Hindi |
| [Styling and layout](docs/styling.md) | Themes and screen sizes |
| [Privacy and security](docs/security.md) | What is stored, the security policy |
| [Configuration](docs/configuration.md) | Settings and the build |
