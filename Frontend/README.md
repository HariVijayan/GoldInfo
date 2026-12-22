# Frontend

React + TypeScript + Vite. It calls the backend in `../Backend` and shows the results. Every statistic is calculated by the backend; the frontend only fetches, labels and draws.

## Run

From the project folder (one level up), `./start.sh` installs everything and starts both halves. By hand, from this folder:

```
npm ci          # exact versions from package-lock.json
npm run dev     # http://localhost:5173
npm run build   # type check + production build
npm run lint
```

`requirements.txt` is a readable record of the direct dependencies and the exact versions installed. After changing a package run `node scripts/generate-requirements.mjs` to refresh it (`--check` fails when it is out of date).

## Settings (`.env`)

| Variable | Meaning |
| --- | --- |
| `VITE_PROJECT_NAME` | The project name shown in the header, the page title, the footer and messages. Change it here to rename the app. |
| `VITE_API_BASE_URL` | Where the backend lives (default `http://127.0.0.1:8000`). |
| `VITE_REQUEST_TIMEOUT_MS` | Longest a run may take before the app gives up waiting (default 15 minutes). Keep it above the backend's `APP_MODEL_TIMEOUT_SECONDS`. |

## The functions and their sections

The app has four functions, one folder each under `src/components/`. Inside a function, **one file is one section of its dashboard**; each file starts with a comment naming the section. Pieces used by every function live in `common/`.

```
src/components/
  common/            shared by every function
    AiOverviewPanel      the written summary (or why there is none)
    AgentProgressPanel   the live steps of a run
    ProcedurePanel       what the tab does, step by step
    MetadataPanel        run details and downloadable files
    DashboardLayout, ChartParts, FormControls, StatusPanels, CollapsiblePanel, the chart types
  layout/            the frame: header and tabs, footer, model selector, retail charge
  analysis/          Historical analysis, 10 sections
    AnalysisHero (overall summary) · BuyingSignalPanel · ChartControlsBar (timeframe) ·
    PriceHistoryPanel (chart) · IndexedComparisonPanel (what moved the INR price) ·
    RoughRidePanel · PeriodChangePanel (monthly change) · DailyMovesPanel ·
    SeasonalityPanel (average change by calendar month) · FetchedDataStatistics (left and right columns)
  savings/           Savings (Lumpsum), 9 sections
  savingsMonthly/    Savings (Monthly), 7 sections
  forecast/          Forecast, 9 sections (the last tab)
  savingsShared/     form parts both savings functions use
```

Each function has the same shape: `*Controls` (the inputs), `*Dashboard` (puts the sections together), and the section files. Every function runs over one live stream (`src/api/shared/runStream.ts`), so every function shows Agent progress while it works.

Other folders are organised by layer, then by function: `api/`, `hooks/`, `types/`, `utils/`, `config/`.

## AI Overview and the model dropdown

The header dropdown chooses the model that writes the AI Overview, or "No AI Overview (statistics only)". With that choice the request carries `ai_overview_enabled: false`, the backend never checks for a model, and the overview panel is not shown. The overview is always optional: a stopped model never blocks the statistics.

## Buying signal benchmarks

The Historical analysis tab labels today's price Best, Good, Okay, Bad or Terrible against the average of each earlier period. The user can type their own percentages for Best, Good, Bad and Terrible; the labels change at once, in the browser, without a new request, because the server already sent how far today's price is from each average. The defaults come from the backend's `.env`.
