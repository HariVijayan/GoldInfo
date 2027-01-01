# Features and calculations

## Contents

1. [Shared foundations](#1-shared-foundations)
2. [Price analysis](#2-price-analysis)
3. [Trend analysis](#3-trend-analysis)
4. [Forecast](#4-forecast)
5. [Savings, lump sum](#5-savings-lump-sum)
6. [Savings, monthly](#6-savings-monthly)

## 1. Shared foundations

### 1.1 Price in rupees

| Step | Rule |
| --- | --- |
| Sources | `GC=F` gold futures (USD per troy ounce) and `INR=X` (rupees per USD), daily closes |
| Alignment | Only dates present in both series. Nothing is filled in or interpolated. |
| Per ounce | gold USD × INR per USD |
| Per gram | per ounce ÷ 31.1034768 |
| "Latest" price | The last aligned day in the downloaded data, which can be up to 24 hours old |

### 1.2 Original and retail

Retail price = original price × (1 + charge ÷ 100). The charge is 0 to 100, default 15. It stands in for import duty, GST, making charges and dealer spread. Real shops do not charge a flat percentage; this is a stand-in because daily retail prices are not available.

Only rupee gold prices get the charge. Gold in USD and the exchange rate never do.

## 2. Price analysis

```mermaid
flowchart LR
    A[Download or reuse] --> B[Align and convert] --> C["Statistics<br/>original + retail"] --> D[Buying signal] --> E[AI Overview]
```

### 2.1 Statistics

| Figure | Rule |
| --- | --- |
| One session change | Latest against the previous trading day |
| 7 day and 30 day change | Latest against the last price on or before 7 or 30 calendar days earlier |
| High and low | Highest and lowest in the period, with dates |
| Position in range | (latest − low) ÷ (high − low), as a percentage |
| Below the high | (high − latest) ÷ high |

A figure that cannot be calculated (for example not enough days) is left empty.

### 2.2 Buying signal

**Question:** is today cheap or costly compared with the average of earlier periods?

Gap = (today − average of the window) ÷ average. Negative means cheaper.

| Label | Rule | Default |
| --- | --- | --- |
| Best | cheaper by at least | 10% |
| Good | cheaper by at least | 3% |
| Okay | anything between | |
| Bad | pricier by at least | 3% |
| Terrible | pricier by at least | 10% |

| Rule | Detail |
| --- | --- |
| Windows | 1W, 2W, 3W, 1M, 2M, 3M, 6M, 9M, 1Y, 2Y, 3Y, 5Y, 10Y, and MAX when the period is `max` |
| Today | Excluded from each average |
| Coverage | A window is used only if the data reaches its start, within 7 days and never more than a quarter of the window |
| Minimum | At least 2 earlier prices |
| Level | A gap under 0.05% is described as about the same |
| Headline | The longest window the data covers |

The response carries each gap, so the screen can relabel with your own percentages without a new request. The signal is not sent to the model. It describes the past and predicts nothing.

## 3. Trend analysis

```mermaid
flowchart TD
    A[Prices in the chosen range] --> B["Smooth: centred rolling average<br/>(3 sessions)"]
    B --> C["Find turns: average moves back by<br/>threshold × 0.35"]
    C --> D[Move each turn to the real high or low nearby]
    D --> E["Keep moves of at least the threshold<br/>(turn to turn)"]
    E --> F["Pick up to 'limit' spikes and falls"]
    F --> G[Search Google News for each]
    G --> H[Score headlines, keep the best 5]
```

### 3.1 Detection rules

| Rule | Why |
| --- | --- |
| Spikes use the spike threshold and falls the fall threshold, found separately | One setting never changes the other's results |
| A move still running at the end of the data is not reported | It has not turned, so its peak is unknown |
| The newest session is never a turning day | Nothing came after it |
| Only days inside a chosen date range are used | Including to confirm a turn |
| `selection` | `largest` move, `latest`, or `earliest`; the list is then shown newest first |

Each result has the trend start and end dates, the turning day (inference date), number of sessions, start and turning prices and the move in percent. Prices here are original rupees per gram.

### 3.2 News

| Item | Value |
| --- | --- |
| Source | Google News RSS, India edition, English |
| Query | "gold price" with surge, rally or jumps for spikes; falls, drops or slumps for falls |
| Dates | From the trend start to two days after the turn |
| Limits | 2 MB feed, 300 character titles, duplicates removed, 4 searches at once, 10 second timeout |
| Status per period | `found`, `none_relevant`, `unavailable` |

### 3.3 Headline score

A small classifier (word and word-pair TF-IDF with logistic regression) is trained at first use from `training_data/headlines.csv` to answer "is this about the gold market price?". The score is then multiplied:

| Headline says | Factor |
| --- | --- |
| The same direction as the trend | 1.0 |
| No direction | 0.9 |
| Both directions | 0.85 |
| The opposite direction | 0.35 |
| Nothing about gold or bullion | a further 0.5 |

Headlines scoring at least 0.50 are kept, the best 5, shown oldest first. **A score means relevance, not proof of cause.** To improve it, add labelled rows to the CSV.

## 4. Forecast

```mermaid
flowchart LR
    A[Full history] --> B["Weekly (Friday close)<br/>or daily rows"]
    B --> C["Model 1: gold in USD"]
    B --> D["Model 2: USD/INR"]
    C --> E[INR per gram = gold × rate ÷ 31.1034768]
    D --> E
    E --> F[Range, backtest, warnings]
```

### 4.1 Model

| Item | Detail |
| --- | --- |
| Target | Next step's log return |
| Algorithm | StandardScaler + RidgeCV, 16 strengths from 0.1 to 10,000, chosen with 5 time-ordered folds |
| Recursion | Each predicted price is added to the history and features are recalculated |
| Safety clip | A predicted return is limited to 4 standard deviations |
| Range | 80% interval: error on unseen data × 1.2816 × √steps |

| Setting | Weekly | Daily |
| --- | --- | --- |
| Return lags | 1, 2, 3, 4, 8, 13 | 1, 2, 3, 5, 10, 21 |
| Mean windows | 4, 13, 26 | 5, 21, 63 |
| Volatility windows | 4, 13 | 5, 21 |
| Distance from average | 52 | 252 |
| Momentum | 26 | 126 |
| Minimum history | 156 rows | 780 rows |
| History drawn | 156 rows | 780 rows |
| Future dates | every 7 days | Monday to Friday (holidays ignored) |

The horizon is given in weeks (1 to 104); daily runs use 5 steps per week.

### 4.2 Backtest

The method is refitted at up to 16 past dates and compared with what really happened, against a "price stays the same" guess. The measure is average percentage error.

| | Weekly | Daily |
| --- | --- | --- |
| Horizons | 1, 3, 6 months, 1 year | 1 week, 1, 3, 6 months, 1 year |
| Gap between test dates | 26 steps | 126 steps |
| Minimum training | 156 | 756 |

Fewer than 3 test dates means no backtest. If the model does not beat "no change" at the longest horizon, a warning says so. A failed backtest still returns the forecast.

The retail forecast is the same path multiplied by the charge, so percentages and errors are identical.

## 5. Savings, lump sum

Gold bought once on a date, against the same money in an interest-bearing account.

| Rule | Detail |
| --- | --- |
| Start | The first trading day on or after your date; a warning says if it moved. At least one later day is needed. |
| Gold cost | grams × start price × (1 for original, 1 + charge for retail) |
| Value | Always at the market price, which is roughly what a seller gets |
| Savings amount | The gold cost, unless you give an amount |
| Interest | Simple: P(1 + rt). Compounded: P(1 + r/n)^(nt), with t = days ÷ 365.25 |
| Winner | By percentage growth, so different amounts compare fairly. Under 0.005 points is a tie. |

Figures returned for each view:

| Group | Figures |
| --- | --- |
| Gold | Cost, value now, gain, change, yearly growth, best and worst value, largest fall from a peak, volatility |
| Savings | Principal, final value, interest, change, yearly growth, effective yield |
| Comparison | Winner, gap, break-even interest rate, share of days gold was ahead, grams the savings could buy then and now |
| Currency effect | How much came from gold in USD, the rupee, and the retail charge |
| Calendar years | Each year's change; partial first and last years are marked |
| Holding periods | For every possible start date: 1, 3, 5 and 10 year outcomes (overlapping, so not independent) |

## 6. Savings, monthly

The same amount every month into gold or a recurring deposit (RD).

```mermaid
flowchart LR
    A["1st of month<br/>money paid"] --> B["RD: deposited"]
    A --> C["Gold: waits as cash"]
    C --> D["Buys on a day<br/>from 1st to 10th"]
```

| Rule | Detail |
| --- | --- |
| Buy rule | `lowest_in_window`: the cheapest day from the 1st to the 10th. `first_trading_day`: the first one. |
| Hindsight | The cheapest day is only known afterwards, so it flatters gold. The **timing edge** shows by how much. |
| Skipped months | Window already passed, not finished, or without data. Skipped on both sides and listed. |
| Waiting money | Counts as cash in the gold side and earns nothing |
| Returns | XIRR for both, so the timing of each payment counts |
| Winner | By final value; a gap under 0.005% of the money paid in is a tie |
| Also | Break-even RD rate, best and worst lead, share of days ahead, year-end positions, cheapest and dearest purchase |

The timeline is calculated daily and sent weekly.
