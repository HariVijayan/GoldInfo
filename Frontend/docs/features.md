# Features

Calculations are described in the [backend features document](../../Backend/docs/features.md).

| Tab | Components |
| --- | --- |
| Price analysis | `components/analysis/`: summary, buying signal, timeframe, price chart, what moved the INR price, how rough the ride was, monthly change, daily moves, calendar months, statistics |
| Trend analysis | `components/trend/`: inputs, spikes and falls with their headlines |
| Savings (Lumpsum) | `components/savings/` |
| Savings (Monthly) | `components/savingsMonthly/` |
| Forecast | `components/forecast/` |

Shared pieces are in `components/common/`: AI Overview, Agent progress, Procedure, run details and files, charts and form controls.

## Shared behaviour

- **Disclaimer:** `layout/DisclaimerOverlay.tsx`, on every page load. The page behind is inert until accepted.
- **Retail charge and Original/Retail toggle:** apply across tabs.
- **AI model:** chosen in the header, or "No AI Overview". Shows "Admin Disabled" when the server has switched it off.
- **Buying signal benchmarks:** changing them relabels the results in the browser.
