# Translations

All translation happens in the browser. The language list is in `src/i18n/translate.ts`.

## 1. Languages

English (`english.json`, 865 keys) is the source. Every other file has exactly the same keys in the same order.

| Language | File | Keys | Shown in English |
| --- | --- | --- | --- |
| Assamese | `assamese.json` | 865 | 13 |
| Bengali | `bengali.json` | 865 | 10 |
| Gujarati | `gujarati.json` | 865 | 10 |
| Hindi | `hindi.json` | 865 | 10 |
| Kannada | `kannada.json` | 865 | 10 |
| Malayalam | `malayalam.json` | 865 | 10 |
| Manipuri | `manipuri.json` | 865 | 673 |
| Marathi | `marathi.json` | 865 | 10 |
| Odia | `odia.json` | 865 | 12 |
| Punjabi | `punjabi.json` | 865 | 12 |
| Tamil | `tamil.json` | 865 | 10 |
| Telugu | `telugu.json` | 865 | 10 |
| Urdu | `urdu.json` | 865 | 12 |

A few strings stay in English everywhere on purpose (brand and technical names). **Manipuri is mostly untranslated.** The translations are everyday wording and have not been reviewed by native speakers.

**Right to left:** Urdu text is translated, but the page layout is still left to right.

**Fonts:** none are bundled for Indian scripts. Meitei Mayek in particular is missing on some devices.

## 2. How text is translated

```mermaid
flowchart TD
    A[Text to show] --> B{Fixed screen text?}
    B -- "yes: tr / trx by key" --> C{Key in this language?}
    B -- "no: tv, config labels and server messages" --> D{Matches an English entry or template?}
    D -- yes --> C
    D -- no --> E[Shown in English]
    C -- yes --> F[Translated]
    C -- no --> E
```

| Function | Use |
| --- | --- |
| `tr(key, values)` | Fixed text |
| `trx(key, values)` | Fixed text containing markup |
| `tv(text)` | Text built elsewhere, matched against English templates with `{0}` placeholders |
| `translateOr(text, key)` | Server text, with a generic translated line if unmatched |
| `describeFile(name, description)` | File descriptions |

**Not translated:** AI Overview text, news headlines, file contents, and brand or unit names.

## 3. Adding a language

1. Copy `english.json` to `<language>.json` and translate the values. Keep every key and every `{0}` placeholder.
2. Add it to the `Language` type, `LANGUAGE_OPTIONS` (label in its own script, HTML language code, date locale) and the table of loaded languages in `translate.ts`.
3. Check long labels at phone width. A right-to-left language (Urdu) also needs the page direction set and the styles mirrored.
4. If the script is rare on phones and computers (Meitei Mayek), bundle a font.

**Style:** everyday spoken words. Where no common word exists, write the English word in that script.

**When a backend message changes,** update `english.json` and every language, or it shows in English.

## 4. Sections of the source file

Each section is usually one component.

| Section | Keys |
| --- | --- |
| `tabs` | 5 |
| `analysisApi` | 2 |
| `common` | 79 |
| `apiErrors` | 1 |
| `forecastApi` | 2 |
| `httpClient` | 6 |
| `savingsDataRangeApi` | 1 |
| `modelCatalogApi` | 1 |
| `runStream` | 3 |
| `serverSentEvents` | 2 |
| `trendApi` | 2 |
| `App` | 2 |
| `AnalysisControls` | 2 |
| `AnalysisDashboard` | 5 |
| `AnalysisHero` | 7 |
| `BuyingSignalPanel` | 9 |
| `ChartControlsBar` | 4 |
| `DailyMovesPanel` | 8 |
| `FetchedDataStatistics` | 6 |
| `IndexedComparisonPanel` | 3 |
| `PeriodChangePanel` | 4 |
| `PriceHistoryPanel` | 5 |
| `RoughRidePanel` | 9 |
| `SeasonalityPanel` | 4 |
| `AgentProgressPanel` | 8 |
| `AiOverviewPanel` | 4 |
| `ChartParts` | 2 |
| `DashboardLayout` | 1 |
| `MetadataPanel` | 11 |
| `ProcedurePanel` | 4 |
| `EndOfHorizonPanel` | 3 |
| `ForecastControls` | 4 |
| `ForecastMainChartPanel` | 10 |
| `ForecastSeriesCards` | 3 |
| `ForecastSummaryPanel` | 3 |
| `ForecastTable` | 5 |
| `PeriodChangesPanel` | 4 |
| `ProjectedPathsPanel` | 3 |
| `RangeLandingPanel` | 4 |
| `RangeWidthPanel` | 3 |
| `AppShell` | 11 |
| `ErrorBoundary` | 2 |
| `ModelSelector` | 8 |
| `RetailPricingControls` | 4 |
| `CurrencyEffectPanel` | 10 |
| `GoldDrawdownPanel` | 3 |
| `GoldLeadPanel` | 3 |
| `HoldingPeriodTable` | 10 |
| `SavingsControls` | 9 |
| `SavingsGrowthPanel` | 3 |
| `SavingsHero` | 9 |
| `SavingsStatsGrid` | 6 |
| `YearlyReturnsPanel` | 4 |
| `YearlyReturnsTable` | 4 |
| `CostComparisonPanel` | 5 |
| `GoldLeadOverRdPanel` | 3 |
| `InstallmentsTable` | 8 |
| `MonthlyControls` | 6 |
| `MonthlyGrowthPanel` | 2 |
| `MonthlyHero` | 9 |
| `MonthlyStatsGrid` | 8 |
| `YearEndTable` | 5 |
| `SavingsFormParts` | 4 |
| `ConfidenceInfo` | 3 |
| `TrendControls` | 10 |
| `TrendPeriodCard` | 5 |
| `TrendResults` | 6 |
| `analysisConfig` | 1 |
| `buyingSignalConfig` | 8 |
| `procedureContent` | 58 |
| `savingsMonthlyConfig` | 2 |
| `savingsSharedConfig` | 2 |
| `aiOverviewConfig` | 1 |
| `chartRangeConfig` | 6 |
| `displayLabels` | 2 |
| `priceSeriesConfig` | 8 |
| `projectConfig` | 1 |
| `trendConfig` | 8 |
| `useModelSelection` | 1 |
| `useRetailPricing` | 1 |
| `useTrendRun` | 4 |
| `analysisRunDetails` | 8 |
| `buyingSignalBenchmarks` | 10 |
| `priceChartLayout` | 4 |
| `forecastRunDetails` | 7 |
| `savingsInputValidation` | 2 |
| `savingsRunDetails` | 6 |
| `savingsTakeaways` | 12 |
| `monthlyRunDetails` | 5 |
| `monthlyTakeaways` | 11 |
| `savingsMonthlyInputValidation` | 1 |
| `savingsFormatters` | 3 |
| `aiOverviewDescription` | 4 |
| `artifactFiles` | 1 |
| `chartRange` | 1 |
| `formatters` | 1 |
| `retailChargeInput` | 1 |
| `distribution` | 1 |
| `periodReturns` | 1 |
| `seasonality` | 1 |
| `AnalysisView` | 1 |
| `ForecastView` | 4 |
| `SavingsMonthlyView` | 1 |
| `SavingsView` | 1 |
| `TrendView` | 4 |
| `progress` | 0 |
| `errors` | 67 |
| `language` | 1 |
| `disclaimer` | 12 |
| `metrics` | 41 |
| `fallback` | 2 |
| `theme` | 3 |
| `words` | 46 |
| `files` | 13 |
| `menu` | 3 |
| `agentSteps` | 79 |
