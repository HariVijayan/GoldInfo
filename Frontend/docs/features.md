# Features

How numbers are calculated: [backend features](../../Backend/docs/features.md).

## 1. On every tab

| Element | What it does |
| --- | --- |
| Procedure | Explains what the tab does: what goes in, how it works, what comes out |
| Agent progress | The live steps of the run, with time taken |
| AI Overview | The model's summary for the chosen view; hidden when skipped |
| Run details and files | Inputs used, request information and downloadable files |

## 2. Header

| Control | Effect |
| --- | --- |
| Theme | Light or dark |
| Language | All fixed text and most server messages |
| AI model | A model, or no AI Overview. "Admin Disabled" and locked when the server switched it off. A refresh button rereads the list. |
| Retail charge | 0 to 100 percent, default 15 |
| Original / Retail | Which prices are shown, on all tabs |

## 3. Price Analysis

**Inputs:** history period (1, 3, 6 months, 1, 2, 5, 10 years, Max; default 1 year).

| Section | Shows |
| --- | --- |
| Summary | Latest price per gram and where it sits between low and high |
| Buying signal | Best to Terrible against earlier periods; percentages editable |
| Time range bar | 1W to 10Y and MAX for the charts below (default MAX) |
| Price history | Price line with 50 and 200 session averages |
| What moved the INR price | Gold in USD against the exchange rate, indexed |
| How rough the ride was | Fall from peak and 20 session volatility |
| Period changes | Monthly or yearly changes, when the data is long enough |
| Daily moves | Spread of daily changes (needs 30) |
| Calendar months | Average by month (needs 3 years) |
| Statistics | The full figures |

Charts draw at most 1000 points.

## 4. Trend Analysis

**Inputs:** a period or date range, spike and fall sizes, how to pick (largest, latest, earliest), how many (10 by default).
**Results:** a card per spike and fall with dates, prices, move and up to 5 headlines, each with a confidence percentage and an explanation of what it means.

## 5. Savings (Monthly)

**Inputs:** start date, monthly amount, interest rate, compounding, buying rule.
**Sections:** headline, statistics, growth, gold's lead over the RD, cost comparison, year-end table, installments table.

## 6. Savings (Lumpsum)

**Inputs:** start date (limited to the available range), grams, optional savings amount, interest rate, compounding.
**Sections:** headline comparison, statistics, growth chart, gold's lead, drawdown, currency effect, yearly returns (chart and table), holding period table.

## 7. Forecast

**Inputs:** horizon (3, 6 months, 1, 2 years; default 1 year) and step (daily, the default, or weekly).

| Section | Shows |
| --- | --- |
| Summary and end of horizon | Where the path ends, with its range |
| Main chart | History (6 months, 1 or 3 years; default 1 year) and the projected path |
| Series cards, projected paths | Gold in USD, the exchange rate, INR per gram |
| Range width and landing | How uncertainty grows and where the price may land |
| Period changes, table | The path in numbers |

## 8. Disclaimer

Shown on every page load. It can be accepted after 5 seconds, and the language and theme can be changed on it. Until then the page behind cannot be used.
