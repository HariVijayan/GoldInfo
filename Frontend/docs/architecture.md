# Architecture

## 1. Folders

```
src/
├── app/          App.tsx (the page) and AppProviders
├── views/        one entry per tab
├── components/   common/, layout/, and one folder per feature
├── hooks/        run state per feature and shared behaviour
├── api/          addresses, requests, streaming, response checks
├── config/       options, labels, defaults, procedure text
├── context/      shared state: model choice, retail pricing
├── utils/        formatting and chart data preparation
├── types/        shapes of data
├── i18n/         translations
├── theme/        light and dark
└── styles/       plain CSS
```

Inside most folders, files are grouped by feature.

## 2. How a tab works

```mermaid
flowchart LR
    C["*Controls<br/>inputs"] --> H["use*Run hook<br/>state of the run"]
    H --> A["api/<br/>stream request"]
    A --> B[(Backend)]
    B --> A --> H --> D["*Dashboard<br/>places sections"]
    D --> P["Panels<br/>one file per section"]
```

| Rule | Detail |
| --- | --- |
| A tab is created on first opening, then kept | Inputs and results survive tab switches |
| Each tab is loaded on demand and has its own error boundary | A crash in one tab leaves the others working |
| One run per tab | Starting again cancels the previous one (`useAbortableRun`) |
| Changing the retail charge reruns results that depend on it | `useRerunOnRetailChargeChange` |

## 3. Shared state

| State | Where | Kept after reload |
| --- | --- | --- |
| Theme | `theme/theme.ts` | Yes |
| Language | `i18n/translate.ts` | Yes |
| Retail charge, Original/Retail | `context/retailPricing` | Yes |
| Buying signal percentages | `useBuyingBenchmarks` | No |
| AI model | `context` with `useModelCatalog`, `useModelSelection` | Chosen again from the server list |
| Inputs and results | each tab | No |

## 4. Startup

```mermaid
sequenceDiagram
    participant U as Visitor
    participant A as App
    participant B as Backend
    A->>U: Disclaimer (page behind is inactive)
    A->>B: GET /api/models
    B-->>A: models, or AI disabled
    U->>A: I Understand (after 5 seconds)
    A->>U: Price Analysis tab
```

## 5. Errors

Request failures become an `ApiRequestError` with a kind (network, timeout, http, stream, unreadable or invalid response) and a readable message, plus the request id and any files made before the failure. Rendering failures are caught by `ErrorBoundary`.
