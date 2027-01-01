# Gold Trends

A web app for people in India who want to understand how the price of 24K gold in rupees has moved. It downloads international gold prices and the dollar to rupee rate, calculates everything in Python, and draws the results. An optional local AI model writes a short summary of the finished numbers.

> **It tracks trends. It does not quote prices.** Figures are estimates built from international gold futures. They are not jeweller prices, not evidence of a price, and not financial advice.

## Contents

1. [What you can do](#1-what-you-can-do)
2. [How it fits together](#2-how-it-fits-together)
3. [Ideas that shape the whole project](#3-ideas-that-shape-the-whole-project)
4. [Run it on your machine](#4-run-it-on-your-machine)
5. [Project layout](#5-project-layout)
6. [Documentation map](#6-documentation-map)
7. [Words used in this project](#7-words-used-in-this-project)

## 1. What you can do

| Tab | Question it answers | What you give it | What you get |
| --- | --- | --- | --- |
| Price Analysis | How has gold moved, and is today cheap or costly compared with before? | A history period | Latest price, changes, highs and lows, a buying signal, charts |
| Trend Analysis | When did gold jump or drop sharply, and what was in the news? | A period or date range, and move sizes | Spikes and falls with related headlines |
| Savings (Monthly) | What if I had bought gold every month instead of an RD? | A monthly amount and buying rule | Installments, returns, break-even rate |
| Savings (Lumpsum) | What if I had bought gold once instead of saving the money? | A start date, grams, interest rate | Side-by-side growth, yearly results, drawdown |
| Forecast | Where might the price go, going by its past alone? | A horizon and step size | A projected path with a range, and how the method did on past data |

Every tab can show **Original** (international price in rupees) or **Retail** (with a flat percentage added), and can be read in English or 13 Indian languages.

## 2. How it fits together

```mermaid
flowchart LR
    U([Your browser]) -- "page, port 5173" --> F["Frontend<br/>React app (Vite)"]
    U -- "/api, port 8000" --> B["Backend<br/>FastAPI"]
    B <--> D[("artifacts/<br/>saved prices")]
    B --> L[("logs/")]
    B -- prices --> Y[(Yahoo Finance)]
    B -- headlines --> G[(Google News RSS)]
    B -. summary .-> O["Ollama<br/>(optional)"]
```

The app runs on your own machine. The browser calls the backend directly, so the backend must list the page's address in `APP_CORS_ORIGINS` (the default already does).

A single run looks like this:

```mermaid
sequenceDiagram
    participant U as Browser
    participant B as Backend
    participant S as Saved prices
    participant Y as Yahoo Finance
    participant O as Ollama

    U->>B: POST /api/.../stream
    B->>B: Check limits and validate input
    B->>S: Fresh copy for this period?
    alt No
        B->>Y: Download gold and USD/INR
        B->>S: Save
    end
    B-->>U: Progress steps and data files
    B->>B: Calculate every statistic
    opt AI Overview allowed and a model is available
        B->>O: Finished numbers only
        O-->>B: Short summary
    end
    B-->>U: Final result
```

## 3. Ideas that shape the whole project

| Idea | What it means in practice |
| --- | --- |
| Python calculates, the model only words it | The model never fetches, calculates or decides. Without it you still get every number. |
| Failures shrink the result, not break it | No model: no summary. News down: trends without headlines. Refresh fails in savings: the last copy, clearly marked. |
| Simple over clever | Saved price files instead of a cache server. A background thread instead of cron. No database. |
| Private by default | No accounts, cookies or tracking. IP addresses are not logged. Entered values are. |
| Protected against misuse | Strict input checks, rate limits, size limits, safe error messages. There is no login. |

### 3.1 Languages

English, Assamese, Bengali, Gujarati, Hindi, Kannada, Malayalam, Manipuri (Meitei Mayek), Marathi, Odia, Punjabi, Tamil, Telugu and Urdu. Manipuri is only partly translated; the rest of its text shows in English. See [translations](Frontend/docs/translations.md).

### 3.2 The AI Overview switch

`APP_AI_OVERVIEW_ENABLED=false` in `Backend/.env` stops the app contacting Ollama at all, whatever the screen or a direct API call asks for. It does not stop an Ollama program running on the machine.

## 4. Run it on your machine

**Needs:** Python 3.12 or newer, Node.js 22.12 or newer, internet access. Ollama is optional.

```bash
# Terminal 1
cd Backend
pip install -r requirements.txt
python -m uvicorn main.app:app --reload     # http://127.0.0.1:8000

# Terminal 2
cd Frontend
npm ci
npm run dev                                 # http://localhost:5173
```

For the AI Overview, install [Ollama](https://ollama.com), run `ollama pull qwen2.5:1.5b`, and set `APP_AI_OVERVIEW_ENABLED=true` in `Backend/.env`.

## 5. Project layout

```
GoldInfo/
├── Backend/
│   ├── main/        application code (api, core, services)
│   ├── test/        tests, mirroring main/
│   ├── docs/        backend documentation
│   └── .env         backend settings
├── Frontend/
│   ├── src/         React app
│   ├── docs/        frontend documentation
│   └── .env         build settings
└── README.md        you are here
```

## 6. Documentation map

| You want to know | Read |
| --- | --- |
| The backend at a glance | [Backend/README.md](Backend/README.md) |
| How each number is calculated | [Features and calculations](Backend/docs/features.md) |
| Endpoints and response shapes | [APIs](Backend/docs/api.md) |
| Where data comes from and what is saved | [Data and artifacts](Backend/docs/artifacts.md) |
| The AI Overview | [LLM](Backend/docs/llm.md) |
| Limits, privacy, protections | [Security](Backend/docs/security.md), [Logging](Backend/docs/logging.md) |
| Every module, function and message | [Backend reference](Backend/docs/reference/code.md), [Frontend reference](Frontend/docs/reference/code.md) |
| The frontend at a glance | [Frontend/README.md](Frontend/README.md) |

## 7. Words used in this project

| Word | Meaning |
| --- | --- |
| Troy ounce | The unit gold is traded in: 31.1034768 grams |
| Gold futures (`GC=F`) | COMEX exchange price of gold in US dollars, used as the market price |
| `INR=X` | Rupees per US dollar |
| Original / Retail view | Without / with the flat retail charge |
| Session | One trading day with a price |
| Spike / Fall | A sharp rise / drop that has since turned back |
| RD | Recurring deposit: a fixed amount saved every month |
| XIRR | Yearly return that accounts for when each payment was made |
| Artifact | A data file: either saved prices on the server, or a download from a run |
