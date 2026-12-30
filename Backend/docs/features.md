# Features

All prices start as COMEX gold futures (`GC=F`, USD per troy ounce) and the USD/INR rate (`INR=X`). Dates present in both are kept, with no interpolation. INR per gram = USD per ounce x INR per USD / 31.1034768.

**Retail view.** The original price plus a flat percentage (default 15). It is a stand-in for duty, tax, making charges and dealer spread.

## Price analysis

Statistics of INR per gram over the chosen period, for the original and retail views.

The **buying signal** compares today's price with the average of each earlier window (1W to 10Y, and MAX) that the data covers:

| Label | Rule | Default |
| --- | --- | --- |
| Best | at least this much cheaper than the average | 10% |
| Good | at least this much cheaper | 3% |
| Okay | in between | |
| Bad | at least this much pricier | 3% |
| Terrible | at least this much pricier | 10% |

The response includes each window's gap, so the frontend can relabel with the user's own percentages without a new request. It is not sent to the model.

## Trend analysis

1. Prices are smoothed with a rolling average. A trend ends when the average turns back by a set share of the threshold.
2. The turn is moved to the real high or low. A trend that has not turned yet is not reported.
3. Google News RSS is searched for each period. A small local classifier (`headline_relevance.py`, trained at first use from `training_data/headlines.csv`) scores the headlines. Up to 5 are kept.

A score is a relevance estimate, not proof of cause. A failed news search empties only that period.

## Forecast

Ridge regression on log returns, one model for gold in USD and one for USD/INR, using the maximum history. INR per gram is derived from the two. The range is an 80% interval from errors on unseen data, widening with the horizon. A walk-forward backtest compares the method with a "no change" guess, and a warning is shown when it does not beat it.

## Savings (lump sum)

Gold bought on a date against the same money in an interest-bearing account. The retail view buys at the retail price and values at the original price. The interest rate is one flat rate; taxes and inflation are ignored.

## Savings (monthly)

The same amount each month into gold or a recurring deposit. By default gold is bought on the cheapest day from the 1st to the 10th. That uses hindsight, so the summary shows how much it helped (the "timing edge"). Unfinished or empty buying windows are skipped on both sides and listed.
