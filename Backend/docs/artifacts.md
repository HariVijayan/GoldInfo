# Data and artifacts

## 1. Sources

| Data | Source | Used by |
| --- | --- | --- |
| Gold futures `GC=F` | Yahoo Finance through yfinance | All features |
| Rupee rate `INR=X` | Yahoo Finance | All features |
| Headlines | Google News RSS | Trend |

## 2. Saved price data

```
artifacts/
└── 1y/
    ├── gold_usd_per_ounce.csv    read back
    ├── usd_inr.csv               read back
    ├── gold_usd_per_gram.csv     derived, for inspection
    ├── gold_inr_per_ounce.csv    derived, for inspection
    ├── gold_inr_per_gram.csv     derived, for inspection
    └── manifest.json             version, period, fetch time, checksums
```

```mermaid
flowchart TD
    A[Run needs a period] --> B{"Copy exists, checks out,<br/>younger than 24 h?"}
    B -- yes --> C[Use it]
    B -- no --> D[Download both series]
    D -- fails --> E[Error 502]
    D --> F[Save, best effort] --> C
```

| Question | Answer |
| --- | --- |
| Which periods are fetched at startup? | `1mo 3mo 6mo 1y 2y 5y 10y max`. `5d` and `ytd` on first use. |
| Who deletes old copies? | A background thread every 24 hours. It never downloads. |
| Is an old copy ever used? | No. Age is checked at each read. |
| What if a save fails? | The run continues with the downloaded data. |
| What if a file is edited or damaged? | The checksum fails and it is downloaded again. |
| Forcing fresh data | Delete `artifacts/`. |
| Savings tabs when a refresh fails | They use the last copy held in memory and say so. |

Safety: paths come only from fixed names; symbolic links are not followed; files are written under a temporary name and renamed, the manifest last; cleanup removes only files the app writes. Checksums catch damage, not someone who can already write to the folder.

## 3. Files a run gives you

These travel inside the response, are built for that request, and are **not saved on the server**.

| Feature | Files |
| --- | --- |
| Analyze | the five price CSVs, `gold_inr_per_ounce_retail.csv`, `gold_inr_per_gram_retail.csv`, `analysis.txt` |
| Trend | `trend_spikes.csv`, `trend_falls.csv`, `trend_spike_articles.csv`, `trend_fall_articles.csv` |
| Forecast | the five price CSVs, `forecast_training_<freq>.csv`, `forecast_<freq>.csv`, `forecast_retail_<freq>.csv`, `forecast_report.txt` |
| Savings | `savings_timeline.csv`, `savings_timeline_retail.csv`, `savings_report.txt` |
| Monthly | `savings_monthly_installments.csv`, `savings_monthly_timeline.csv` (each also `_retail`), `savings_monthly_report.txt` |

Headline and publisher text starting with `= + - @` is prefixed with a quote so a spreadsheet will not run it as a formula.
