# Frontend code reference

Every source file, its own description where it has one, and what it exports.

## `src/`

| File | Exports | Description |
| --- | --- | --- |
| `main.tsx` |  |  |

## `src/api`

| File | Exports | Description |
| --- | --- | --- |
| `apiEnvelope.ts` | `readEnvelope`, `describeFailure`, `readRequestId`, `readFailureMetadata` | Checks that a parsed body has the standard response shape and returns it. Throws a plain Error when it does not. |
| `apiErrors.ts` | `ApiErrorKind`, `ApiRequestError`, `describeError` | The only error type the API layer throws. The message is always safe to show to a person: it never contains a stack trace or raw server output. artifactFiles carries any files the server produced before it failed. requestId finds the reques |
| `apiGuards.ts` | `isRecord`, `isArtifactFile`, `isAiOverview`, `readArtifactFiles`, `requireThat` | True for the AI Overview block every result carries, generated or not. |
| `apiRoutes.ts` | `API_BASE_URL`, `API_ROUTES`, `ApiRoutePath`, `buildApiUrl` | The single place that says where the backend lives and which paths it offers. Every request in the app is built from this file. Keep the paths identical to Backend/main/api/api_routes.py. |
| `httpClient.ts` | `STREAM_TIMEOUT_MS`, `requestJson`, `openEventStream` | The caller's signal: aborting it cancels the request silently. |

## `src/api/analysis`

| File | Exports | Description |
| --- | --- | --- |
| `analysisApi.ts` | `streamGoldAnalysis` |  |

## `src/api/forecast`

| File | Exports | Description |
| --- | --- | --- |
| `forecastApi.ts` | `streamForecast` |  |

## `src/api/savings`

| File | Exports | Description |
| --- | --- | --- |
| `savingsApi.ts` | `streamSavingsComparison` |  |

## `src/api/savingsMonthly`

| File | Exports | Description |
| --- | --- | --- |
| `savingsMonthlyApi.ts` | `streamMonthlySavings` |  |

## `src/api/savingsShared`

| File | Exports | Description |
| --- | --- | --- |
| `savingsDataRangeApi.ts` | `fetchSavingsDataRange` | Both savings tabs use the same market data, so they share this lookup. |

## `src/api/shared`

| File | Exports | Description |
| --- | --- | --- |
| `aiOverviewRequest.ts` | `AiOverviewRequestFields`, `buildAiOverviewRequestFields` | False tells the server not to check or use any model. |
| `modelCatalogApi.ts` | `fetchModelCatalog` |  |
| `runStream.ts` | `RunStreamHandlers`, `streamRun` | Called for every step the run reports ("Agent progress"). |
| `serverSentEvents.ts` | `ParsedServerEvent`, `parseServerSentBlock`, `readServerSentEvents` | The largest amount of unfinished text held while waiting for a block to end. |

## `src/api/trend`

| File | Exports | Description |
| --- | --- | --- |
| `trendApi.ts` | `streamTrendAnalysis` |  |

## `src/app/App`

| File | Exports | Description |
| --- | --- | --- |
| `App.tsx` |  | The page, top to bottom: the fixed header, the price view notice, the five feature tabs, the open tab, and the footer. A tab is created the first time it is opened and then kept (hidden when another tab is shown), so what you entered and th |
| `featureViews.ts` | `FEATURE_VIEWS` | Each tab is loaded the first time it is opened, so the page starts with only what it shows. The chart library travels with the tab that needs it. |
| `index.ts` |  |  |

## `src/app/AppProviders`

| File | Exports | Description |
| --- | --- | --- |
| `AppProviders.tsx` | `AppProviders` | Everything shared across tabs: the retail charge and view, and the AI model choice. |
| `index.ts` |  |  |

## `src/components/analysis`

| File | Exports | Description |
| --- | --- | --- |
| `AnalysisControls.tsx` | `AnalysisControls` | The history period and the button that starts the analysis. |
| `AnalysisDashboard.tsx` | `AnalysisDashboard` | Result of the Price analysis tab, top to bottom: the AI overview, the headline price, the buying signal, the time range controls, every chart across both columns, then the statistics in single columns. |
| `AnalysisHero.tsx` | `AnalysisHero` | Section 1: Overall summary (latest price, changes and the range gauge). |
| `BuyingSignalPanel.tsx` | `BuyingSignalPanel` | Section 2: Buying signal. |
| `ChartControlsBar.tsx` | `ChartControlsBar` | Section 3: Chart timeframe controls. |
| `DailyMovesPanel.tsx` | `DailyMovesPanel` | Section 8: Daily moves. |
| `FetchedDataStatistics.tsx` | `FetchedDataStatistics` | Section 10: Statistics for all fetched data (left and right columns). |
| `IndexedComparisonPanel.tsx` | `IndexedComparisonPanel` | Section 5: What moved the INR (₹) price. |
| `PeriodChangePanel.tsx` | `PeriodChangePanel` | Section 7: Monthly change. |
| `PriceHistoryPanel.tsx` | `PriceHistoryPanel` | Section 4: Chart (the price history). |
| `RoughRidePanel.tsx` | `RoughRidePanel` | Section 6: How rough the ride was. |
| `SeasonalityPanel.tsx` | `SeasonalityPanel` | Section 9: Average change by calendar month. |

## `src/components/common`

| File | Exports | Description |
| --- | --- | --- |
| `AgentProgressPanel.tsx` | `AgentProgressPanel` | Agent progress, shared by every function: the live steps of a run. |
| `AiOverviewPanel.tsx` | `AiOverviewPanel` | AI Overview panel, shared by every function: the written summary, or why there is none. |
| `AreaTrendChart.tsx` | `AreaTrendChart` | The value the area is filled towards, such as 0 for a drawdown. |
| `ChartParts.tsx` | `ChartPanel`, `ChartPanelSection`, `ChartEmptyMessage`, `ChartLegend`, `LineValueTooltip`, `BarValueTooltip` | Small pieces shared by every chart: the panel around it, its sections, the empty message, the legend and the tooltips. |
| `CollapsiblePanel.tsx` | `CollapsiblePanel` | A panel whose body can be folded away. Base of Procedure, Agent progress, Metadata and the data tables. |
| `DashboardLayout.tsx` | `DashboardGrid`, `DashboardSection`, `KeyFindingsPanel`, `MetricCard` | Layout pieces every dashboard is built from: the grid, a titled section, the key findings list and a single metric card. |
| `FormControls.tsx` | `ChoiceGroup`, `FormTextField` | Form controls shared by every function's controls: a choice group and a text field. |
| `IndexedComparisonChart.tsx` | `IndexedComparisonChart` | All three series rebased so the first point is 100. |
| `MetadataPanel.tsx` | `MetadataPanel` | Run details and downloadable files, shared by every function. |
| `ProcedurePanel.tsx` | `ProcedurePanel` | Procedure, shared by every function: what the tab does, step by step. |
| `RunProgressBar.tsx` | `RunProgressBar` | Between two messages the bar eases at most this far ahead of the last one. |
| `RunSkeleton.tsx` | `RunSkeleton` | Grey shapes where the results will appear, shown while a run is working. |
| `ShareDonutChart.tsx` | `ShareDonutChart` | A donut with its own legend, so exact counts never depend on hovering. |
| `StatusPanels.tsx` | `LoadingPanel`, `ErrorPanel` | Panels for the two states of a run that has no result: waiting and failed. |
| `ToneBarChart.tsx` | `ToneBarChart` | Draws a line at zero; leave off for charts that count things. |

## `src/components/forecast`

| File | Exports | Description |
| --- | --- | --- |
| `EndOfHorizonPanel.tsx` | `EndOfHorizonPanel` | Section 6: "Expected change by the end". |
| `ForecastControls.tsx` | `ForecastControls` | How far ahead to forecast, how detailed, and the button that starts it. |
| `ForecastDashboard.tsx` | `ForecastDashboard` | Result of the Forecast tab, top to bottom: the price cards, every chart across both columns, the summary statistics in a single column, then the table of every forecast point. |
| `ForecastMainChartPanel.tsx` | `ForecastMainChartPanel` | Section 2: Main chart (history, forecast and range for the chosen series). |
| `ForecastSeriesCards.tsx` | `ForecastSeriesCards` | Section 1: The three series at a glance (one card each). |
| `ForecastSummaryPanel.tsx` | `ForecastSummaryPanel` | Section 8: "Forecast summary". |
| `ForecastTable.tsx` | `ForecastTable` | Section 9: "Weekly/Daily forecast table". |
| `PeriodChangesPanel.tsx` | `PeriodChangesPanel` | Section 7: "Expected change each week/day". |
| `ProjectedPathsPanel.tsx` | `ProjectedPathsPanel` | Section 3: "Projected paths, side by side". |
| `RangeLandingPanel.tsx` | `RangeLandingPanel` | Section 5: "Where each price could land". |
| `RangeWidthPanel.tsx` | `RangeWidthPanel` | Section 4: "How the range widens". |

## `src/components/layout`

| File | Exports | Description |
| --- | --- | --- |
| `AppShell.tsx` | `AppHeader`, `SkipLink`, `FeatureTabs`, `PriceViewNotice` | The frame around every function: skip link, header, function tabs, price view notice and footer. |
| `DisclaimerOverlay.tsx` | `DisclaimerOverlay` | Everything the reader should know about the figures, shown once per load, here and nowhere else. |
| `ErrorBoundary.tsx` | `ErrorBoundary` | Names the part of the page that failed, for the message. |
| `HeaderMenu.tsx` | `HeaderMenu` | The hamburger button and the drawer it opens from the right. A modal <dialog> gives the focus trap, the Escape key and the inert page for free. |
| `LanguageSelect.tsx` | `LanguageSelect` | The language dropdown, shown in the header and on the opening overlay. |
| `ModelSelector.tsx` | `ModelSelector` | The AI model that writes the AI Overview on every tab. It lives in the header so it can be changed from anywhere. It is optional: choosing "No AI Overview" skips the model entirely (it is not even checked), and every tab still shows its ful |
| `RetailPricingControls.tsx` | `RetailPricingControls` | The retail charge field and the Original / Retail switch, shown beside the page title. The charge is committed (and the data refetched) only when the user finishes: on Enter or when the field loses focus. The switch changes the display at o |
| `ThemeToggle.tsx` | `ThemeToggle` | The light / dark switch, shown in the header and on the opening overlay. |

## `src/components/savings`

| File | Exports | Description |
| --- | --- | --- |
| `CurrencyEffectPanel.tsx` | `CurrencyEffectPanel` | Section 7: "Why gold rose in rupees". |
| `GoldDrawdownPanel.tsx` | `GoldDrawdownPanel` | Section 5: "Gold: falls from its peak". |
| `GoldLeadPanel.tsx` | `GoldLeadPanel` | Section 3: "Gold's lead over savings". |
| `HoldingPeriodTable.tsx` | `HoldingPeriodTable` | Section 9: "Does the start date matter?". |
| `SavingsControls.tsx` | `SavingsControls` | The form for the lumpsum comparison: start date, gold grams, optional savings amount, interest. |
| `SavingsDashboard.tsx` | `SavingsDashboard` | Result of the Savings (Lumpsum) tab, top to bottom: the result cards, every chart across both columns, the statistics in single columns, then the tables. |
| `SavingsGrowthPanel.tsx` | `SavingsGrowthPanel` | Section 2: "Value over time" (growth chart). |
| `SavingsHero.tsx` | `SavingsHero` | Section 1: Overall summary, "Gold or savings since <date>". |
| `SavingsStatsGrid.tsx` | `SavingsStatsGrid` | Section 6: The key numbers (statistics grid). |
| `YearlyReturnsPanel.tsx` | `YearlyReturnsPanel` | Section 4: "Year by year" (yearly returns chart). |
| `YearlyReturnsTable.tsx` | `YearlyReturnsTable` | Section 8: "Year-by-year table". |

## `src/components/savingsMonthly`

| File | Exports | Description |
| --- | --- | --- |
| `CostComparisonPanel.tsx` | `CostComparisonPanel` | Section 4: "Your average cost per gram". |
| `GoldLeadOverRdPanel.tsx` | `GoldLeadOverRdPanel` | Section 3: "Gold's lead over the RD". |
| `InstallmentsTable.tsx` | `InstallmentsTable` | Section 7: "Every installment". |
| `MonthlyControls.tsx` | `MonthlyControls` | The form for the monthly comparison: start date, monthly amount, RD interest, and when gold is bought. |
| `MonthlyGrowthPanel.tsx` | `MonthlyGrowthPanel` | Section 2: "Value over time" (growth chart). |
| `MonthlyHero.tsx` | `MonthlyHero` | Section 1: Overall summary (monthly gold against the recurring deposit). |
| `MonthlyStatsGrid.tsx` | `MonthlyStatsGrid` | Section 5: The key numbers (statistics grid). |
| `SavingsMonthlyDashboard.tsx` | `SavingsMonthlyDashboard` | Result of the Savings (Monthly) tab, top to bottom: the result cards, every chart across both columns, the statistics in single columns, then the tables. |
| `YearEndTable.tsx` | `YearEndTable` | Section 6: "Year-end snapshots". |

## `src/components/savingsShared`

| File | Exports | Description |
| --- | --- | --- |
| `SavingsFormParts.tsx` | `DataRangeCaption`, `RatePresetPicker` | Form parts used by both savings functions: the available date range caption and the interest rate presets. |

## `src/components/trend`

| File | Exports | Description |
| --- | --- | --- |
| `ConfidenceInfo.tsx` | `ConfidenceInfo` | The "i" button that explains the confidence score. It works by click, touch and keyboard. |
| `TrendControls.tsx` | `TrendControls` | The date range, the two thresholds, which trends to show, and the button that starts the run. |
| `TrendPeriodCard.tsx` | `TrendPeriodCard` | 1 for original prices, above 1 when the retail charge applies. |
| `TrendResults.tsx` | `TrendResults` | The Spikes and Falls tabs, with one sort order for both. |

## `src/config/analysis`

| File | Exports | Description |
| --- | --- | --- |
| `analysisChartConfig.ts` | `SHORT_MOVING_AVERAGE_WINDOW`, `LONG_MOVING_AVERAGE_WINDOW`, `ROLLING_VOLATILITY_WINDOW`, `TRADING_PERIODS_PER_YEAR`, `RETURN_HISTOGRAM_BIN_COUNT`, `MINIMUM_CHANGES_FOR_HISTOGRAM`, `MINIMUM_YEARS_FOR_SEASONALITY`, `MONTHLY_RETURN_MINIMUM_SPAN_DAYS`, `YEARLY_RETURN_MINIMUM_SPAN_DAYS` | Tunable settings for the indicators drawn on the price analysis tab. |
| `analysisConfig.ts` | `PERIOD_OPTIONS`, `DEFAULT_PERIOD_VALUE` | The backend accepts only a fixed list of periods (see SUPPORTED_HISTORY_PERIODS in Backend/main/services/analysis/analysis_service.py) and rejects anything else, so every value here must be on that list. |
| `buyingSignalConfig.ts` | `BUYING_RATING_CLASS_NAMES`, `BUYING_SIGNAL_EXPLANATION`, `BENCHMARK_FIELDS` | The CSS class that colours each plain label. Order is best to worst. |

## `src/config/forecast`

| File | Exports | Description |
| --- | --- | --- |
| `forecastConfig.ts` | `FORECAST_HORIZON_OPTIONS`, `DEFAULT_FORECAST_HORIZON_WEEKS`, `FORECAST_FREQUENCY_OPTIONS`, `DEFAULT_FORECAST_FREQUENCY`, `STEPS_PER_WEEK`, `HISTORY_SHOWN_OPTIONS`, `DEFAULT_HISTORY_SHOWN_WEEKS`, `DEFAULT_FORECAST_SERIES_KEY` | Daily forecasts use business days: five steps per calendar week. |

## `src/config/procedure`

| File | Exports | Description |
| --- | --- | --- |
| `procedureContent.ts` | `ProcedureContent`, `PROCEDURE_CONTENT` | What each tab does, written once and shown as-is. It is static on purpose: it describes the method, not any particular result. If a backend pipeline changes, update the matching entry here. |

## `src/config/savings`

| File | Exports | Description |
| --- | --- | --- |
| `savingsConfig.ts` | `MAXIMUM_GOLD_GRAMS`, `MAXIMUM_INR_SAVINGS_AMOUNT`, `DEFAULT_SAVINGS_FORM_VALUES` | Keep these limits identical to the ones in Backend/main/services/savings/savings_service.py. |

## `src/config/savingsMonthly`

| File | Exports | Description |
| --- | --- | --- |
| `savingsMonthlyConfig.ts` | `MAXIMUM_MONTHLY_INVESTMENT_INR`, `MONTHLY_COMPOUNDING_OPTIONS`, `BUY_RULE_OPTIONS`, `DEFAULT_MONTHLY_FORM_VALUES` | Keep this limit identical to Backend/main/services/savings_monthly/monthly_service.py. |

## `src/config/savingsShared`

| File | Exports | Description |
| --- | --- | --- |
| `savingsSharedConfig.ts` | `MAXIMUM_ANNUAL_INTEREST_RATE_PCT`, `COMPOUNDING_OPTIONS`, `INTEREST_RATE_PRESETS_PCT`, `SAVINGS_CHART_MAXIMUM_POINTS` | Keep this limit identical to Backend/main/services/savings/savings_service.py. |

## `src/config/shared`

| File | Exports | Description |
| --- | --- | --- |
| `aiOverviewConfig.ts` | `AI_OVERVIEW_OFF_VALUE`, `AI_OVERVIEW_OFF_LABEL` | The header dropdown's "no AI Overview" choice. It is stored in the same place as a model name, so it can never be mistaken for one (model names never start with an underscore). |
| `chartRangeConfig.ts` | `CHART_RANGE_OPTIONS`, `DEFAULT_CHART_RANGE_KEY`, `RANGE_COVERAGE_TOLERANCE_DAYS`, `MAXIMUM_RENDERED_CHART_POINTS` | Ranges are measured back from the latest observation, not from today. |
| `displayLabels.ts` | `GOLD_LABEL`, `RUPEE_SYMBOL`, `INR_LABEL` | Wording and symbols that must stay identical everywhere gold or rupees are mentioned. Change them here and every label, chart, and tooltip follows. |
| `featureConfig.ts` | `FEATURE_OPTIONS`, `DEFAULT_FEATURE_ID`, `featureTabId`, `featurePanelId` |  |
| `featureIcons.ts` | `FEATURE_ICONS` |  |
| `priceSeriesConfig.ts` | `PriceSeriesOption`, `PRICE_SERIES_OPTIONS`, `DEFAULT_PRICE_SERIES_KEY`, `getPriceSeriesOption` | Used for headings and accessible chart descriptions. |
| `progressConfig.ts` | `PROGRESS_MILESTONES`, `reachedPercent` | Roughly how far through a run each server message is, weighted by how long the work after it usually takes. An estimate for the reader, not a measure. Patterns match the server's English messages. |
| `projectConfig.ts` | `PROJECT_NAME`, `PROJECT_SLUG` | The project name, set by VITE_PROJECT_NAME in Frontend/.env, so renaming the project never needs a code change. The fallback is used only when the setting is missing. |
| `retailPricingConfig.ts` | `DEFAULT_RETAIL_CHARGE_PCT`, `MINIMUM_RETAIL_CHARGE_PCT`, `MAXIMUM_RETAIL_CHARGE_PCT`, `DEFAULT_PRICE_VIEW`, `PRICE_VIEW_OPTIONS`, `RETAIL_CHARGE_STORAGE_KEY`, `PRICE_VIEW_STORAGE_KEY` | Keep these limits identical to Backend/main/services/shared/retail_pricing.py. |
| `toneColors.ts` | `TONE_COLOR_VARIABLES` | One place that decides what up, down, and flat look like in every chart. |

## `src/config/trend`

| File | Exports | Description |
| --- | --- | --- |
| `trendConfig.ts` | `CUSTOM_PERIOD_VALUE`, `TREND_PERIOD_OPTIONS`, `TREND_SELECTION_OPTIONS`, `DEFAULT_TREND_LIMIT`, `MAXIMUM_TREND_LIMIT`, `TrendSortKey`, `TREND_SORT_OPTIONS` |  |

## `src/context/modelCatalog`

| File | Exports | Description |
| --- | --- | --- |
| `ModelCatalogProvider.tsx` | `ModelCatalogProvider` | Loads the installed models once and shares the list and the choice. |
| `modelCatalogContext.ts` | `ModelCatalogContextValue`, `ModelCatalogContext` | The model used for AI overviews. Empty until the list has loaded. |

## `src/context/retailPricing`

| File | Exports | Description |
| --- | --- | --- |
| `RetailPricingProvider.tsx` | `RetailPricingProvider` | Storage can be blocked or full. A failure only costs persistence. |
| `retailPricingContext.ts` | `RetailPricingContextValue`, `RetailPricingContext` | The percentage the data is fetched with. Changes only when committed. |

## `src/hooks/analysis`

| File | Exports | Description |
| --- | --- | --- |
| `useAnalysisChartState.ts` | `useAnalysisChartState` | Which price series and time range the analysis charts show. |
| `useAnalysisRun.ts` | `useAnalysisRun` | Everything the Price analysis tab needs: its inputs, its run, and what to show. |
| `useBuyingBenchmarks.ts` | `useBuyingBenchmarks`, `BuyingBenchmarkControls` | The benchmarks the buying signal is labelled with. Until the user changes them they are the server's defaults (from the latest result); once changed they stay, across new runs, until reset. Changing them never calls the server: the results  |

## `src/hooks/forecast`

| File | Exports | Description |
| --- | --- | --- |
| `useForecastRun.ts` | `useForecastRun` | Everything the Forecast tab needs: its inputs, its run, and what to show. |

## `src/hooks/savings`

| File | Exports | Description |
| --- | --- | --- |
| `useSavingsRun.ts` | `useSavingsRun` | Everything the Savings (Lumpsum) tab needs: its form, its run, and what to show. |

## `src/hooks/savingsMonthly`

| File | Exports | Description |
| --- | --- | --- |
| `useSavingsMonthlyRun.ts` | `useSavingsMonthlyRun` | Everything the Savings (Monthly) tab needs: its form, its run, and what to show. |

## `src/hooks/savingsShared`

| File | Exports | Description |
| --- | --- | --- |
| `useSavingsDataRange.ts` | `useSavingsDataRange` | The first and last date a savings comparison can use. |

## `src/hooks/shared`

| File | Exports | Description |
| --- | --- | --- |
| `useAbortableRun.ts` | `useAbortableRun` | Aborted when a newer run starts or the screen is closed. |
| `useCollapseWhenResultArrives.ts` | `useCollapseWhenResultArrives` | The open/closed state of a panel that should fold away once a result arrives (the procedure panel). It starts open, closes the moment `hasResult` turns true, and the user can open or close it again. Starting a new run does not reopen it. |
| `useMediaQuery.ts` | `useMediaQuery` | True while the CSS media query matches. |
| `useModelCatalog.ts` | `useModelCatalog` | Picks the previous choice if it still exists, else the server default. "No AI Overview" is not a model, so it is always kept. |
| `useModelSelection.ts` | `useModelSelection` |  |
| `useRerunOnRetailChargeChange.ts` | `useRerunOnRetailChargeChange` | Runs `rerun` when the committed retail charge changes, but only if the tab has a result or a run in progress. A tab nobody has used yet is left alone. The first render never triggers a run. |
| `useRetailPricing.ts` | `useRetailPricing` |  |

## `src/hooks/trend`

| File | Exports | Description |
| --- | --- | --- |
| `useTrendRun.ts` | `TrendFormValues`, `useTrendRun` | The Trend analysis tab's inputs and run. |

## `src/i18n`

| File | Exports | Description |
| --- | --- | --- |
| `translate.ts` | `Language`, `LANGUAGE_OPTIONS`, `setLanguage`, `useLanguage`, `dateLocale`, `tr`, `trx`, `tv`, `translateOr`, `describeFile` | In-browser translation. Nothing here talks to the server. tr / trx look up a fixed piece of screen text by its key in the selected language's .json file. tv translates text built elsewhere (config lists, sentences with numbers, the server's |

## `src/theme`

| File | Exports | Description |
| --- | --- | --- |
| `theme.ts` | `Theme`, `setTheme`, `useTheme` | Light or dark: the saved choice, else the browser's preference, else light. |

## `src/types/analysis`

| File | Exports | Description |
| --- | --- | --- |
| `analysisChartTypes.ts` | `AnalysisChartScope` | What the analysis charts are currently showing, in words, for titles and labels. |
| `analysisTypes.ts` | `AnalysisMetrics`, `BuyingRating`, `BuyingBenchmarks`, `BuyingSignalWindow`, `BuyingSignal`, `DatasetMetadata`, `ProcessedGoldData`, `AnalysisRetailView`, `AgentResult` | How far (in percent) today's price must sit from an earlier average to earn each label. Okay is everything between Good and Bad. |

## `src/types/forecast`

| File | Exports | Description |
| --- | --- | --- |
| `forecastTypes.ts` | `ForecastSeriesKey`, `ForecastFrequency`, `ForecastSeriesValues`, `ForecastBounds`, `ForecastPoint`, `HistoryPoint`, `EndOfHorizonSummary`, `BacktestHorizonResult`, `BacktestSummary`, `ForecastModelSeriesDetails`, `ForecastModelDetails`, `ForecastRetailView`, `ForecastResult`, `ForecastState`, `ChartPoint` | Retail versions of the INR-per-gram forecast outputs. Points line up with the original points by step number and history points by date. |

## `src/types/savings`

| File | Exports | Description |
| --- | --- | --- |
| `savingsTypes.ts` | `SavingsRequestParams`, `GoldHoldingSummary`, `InrSavingsSummary`, `SavingsLeader`, `SavingsComparison`, `SavingsSummary`, `CurrencyEffect`, `CalendarYearRow`, `HoldingPeriodOutcome`, `SavingsTimelinePoint`, `SavingsViewData`, `SavingsResult`, `SavingsState`, `SavingsFormValues`, `SavingsFormField`, `SavingsFormErrors` | What the form hands to the API client, already parsed and checked. |

## `src/types/savingsMonthly`

| File | Exports | Description |
| --- | --- | --- |
| `savingsMonthlyTypes.ts` | `BuyRule`, `MonthlyRequestParams`, `MonthlyFormValues`, `MonthlyFormField`, `MonthlyFormErrors`, `MonthlyGoldSummary`, `MonthlyRdSummary`, `MonthlyComparison`, `MonthlySummary`, `MonthlyInstallmentRow`, `MonthlyYearEndRow`, `MonthlyTimelinePoint`, `MonthlyViewData`, `MonthlySkippedMonth`, `MonthlyResult`, `MonthlyState` | Cheapest trading day of the 1st to 10th, or the first trading day. |

## `src/types/savingsShared`

| File | Exports | Description |
| --- | --- | --- |
| `savingsSharedTypes.ts` | `CompoundingMode`, `DatedValue`, `SavingsDataRange` |  |

## `src/types/shared`

| File | Exports | Description |
| --- | --- | --- |
| `aiOverviewTypes.ts` | `AiOverviewStatus`, `AiOverviewGrounding`, `AiOverview` | The AI Overview every tab can carry. It is written from the final statistics only, after all processing is done, and it is optional: the statistics are returned whether or not a model could write it. |
| `apiEnvelopeTypes.ts` | `ApiErrorDetail`, `ApiResponseDetails`, `ApiEnvelope` | The one response format every backend endpoint uses. Mirrors Backend/main/core/responses/api_response.py. |
| `artifactTypes.ts` | `ArtifactFile`, `RunMetadata`, `RunDetailItem` | One label and value in a run's details list. |
| `chartTypes.ts` | `ChartRangeKey`, `ChartRangeLookback`, `ChartRangeOption`, `ToneBarDatum`, `PriceChartPoint`, `ShareSlice`, `LegendItem`, `ChartTooltipEntry`, `ChangeTone` | Null means "everything that was fetched". |
| `featureTypes.ts` | `FeatureId` | The five things the app can do. Each is one tab. |
| `modelTypes.ts` | `AvailableModel`, `ProviderStatus`, `ModelCatalog`, `ModelCatalogState` | False when the administrator has switched the AI Overview off on the server. |
| `priceSeriesTypes.ts` | `PriceSeriesKey`, `PriceSeriesValues`, `PricePoint`, `SeriesPoint` | One dated observation of all three prices. |
| `retailPricingTypes.ts` | `PriceView` | Original: the internationally converted price. Retail: the converted price plus the flat retail charge. |
| `runTypes.ts` | `AgentEvent`, `RunStatus` | One step a run reports while it works (the "Agent progress" list). |

## `src/types/trend`

| File | Exports | Description |
| --- | --- | --- |
| `trendTypes.ts` | `TrendSelection`, `TrendRequestFields`, `TrendArticle`, `TrendPeriod`, `TrendResult` | The request body, as the backend names its fields. An absent field means the default. |

## `src/utils/analysis`

| File | Exports | Description |
| --- | --- | --- |
| `analysisDashboardModel.ts` | `AnalysisDashboardModel`, `buildAnalysisDashboardModel` | Everything the historical dashboard draws for one series and one range. Moving averages and rolling volatility are calculated on the full fetched history and then cropped, so a short range still starts with valid values. Everything else is  |
| `analysisPriceView.ts` | `applyAnalysisPriceView` | Picks the Original or Retail version of a server response. The server computes both views, so this only swaps in the values it sent: there is no price arithmetic here. The AI Overview carries both views itself and is picked by the overview  |
| `analysisRunDetails.ts` | `buildAnalysisRunDetails` |  |
| `axisFormatters.ts` | `formatWholePercentAxis`, `formatOnePercentAxis`, `formatDayCount`, `formatCountAxis` | Axis and tooltip labels shared by the analysis charts. |
| `buyingSignalBenchmarks.ts` | `BenchmarkKey`, `BENCHMARK_KEYS`, `rateDifference`, `describeBuyingComparison`, `applyBenchmarks`, `areBenchmarksEqual`, `BenchmarkCheck`, `checkBenchmarkInputs` | Relabels the buying signal with the user's own benchmarks. The server sends how far today's price is from each earlier average; the label is only a comparison of that gap with the benchmarks, so changing a benchmark needs no new request. Th |
| `historicalPriceData.ts` | `buildHistoricalPricePoints` | Joins the backend's aligned datasets into one row per date holding all three prices. Rows with a missing or non-finite value are skipped rather than drawn as zero. |
| `priceChartLayout.ts` | `PRICE_NAME`, `SHORT_AVERAGE_NAME`, `LONG_AVERAGE_NAME`, `LabelSides`, `chooseExtremeLabelSides`, `buildPriceLegendItems` | Puts each label on the side away from where the extreme happened, so the price line never runs through the text. The extremes are located among the points actually drawn, because thinning can drop the exact high or low. |

## `src/utils/forecast`

| File | Exports | Description |
| --- | --- | --- |
| `forecastChartData.ts` | `ForecastChartModel`, `buildForecastChartModel`, `NiceAxis`, `calculateNiceAxis`, `calculateForecastChartAxis` | History and forecast share one array. The last history point also starts the forecast line and band, so the two lines join without a gap. |
| `forecastDashboardModel.ts` | `buildIndexedForecastPath`, `buildRangeWidthSeries`, `buildEndOfHorizonChangeBars`, `ForecastPeriodChanges`, `buildForecastPeriodChanges`, `ForecastRangeBarModel`, `buildForecastRangeBarModels`, `ForecastExtremes`, `findForecastExtremes` | The last actual observation, then every forecast step, all rebased to 100. |
| `forecastPriceView.ts` | `applyForecastPriceView` | Picks the Original or Retail version of a server response. The server computes both views, so this only swaps in the values it sent: there is no price arithmetic here. |
| `forecastRunDetails.ts` | `buildForecastRunDetails` |  |

## `src/utils/savings`

| File | Exports | Description |
| --- | --- | --- |
| `savingsDashboardModel.ts` | `GrowthChartPoint`, `buildGrowthChartPoints`, `buildLeadRatioSeries`, `buildGoldDrawdown`, `YearlyBarDatum`, `buildYearlyBars` | Turns one savings response into the series and figures the charts need. |
| `savingsInputValidation.ts` | `SavingsFormCheck`, `validateSavingsForm` | Accepts "2,50,000" as well as "250000". Returns null when not a number. |
| `savingsPriceView.ts` | `SavingsViewedResult`, `selectSavingsView` | Picks the Original or Retail version of a server response. The server computes both views, so this only swaps in the values it sent: there is no price arithmetic here. |
| `savingsRunDetails.ts` | `buildSavingsRunDetails` |  |
| `savingsTakeaways.ts` | `buildTakeaways` | Plain-language findings for the lumpsum savings result, written only from numbers the server returned. |

## `src/utils/savingsMonthly`

| File | Exports | Description |
| --- | --- | --- |
| `monthlyPriceView.ts` | `MonthlyViewedResult`, `selectMonthlyView` | Picks the Original or Retail version of a server response. The server computes both views, so this only swaps in the values it sent: there is no price arithmetic here. |
| `monthlyRunDetails.ts` | `buildMonthlyRunDetails` |  |
| `monthlyTakeaways.ts` | `buildMonthlyTakeaways` | Plain-language findings for the monthly savings result, written only from numbers the server returned. |
| `savingsMonthlyDashboardModel.ts` | `MonthlyGrowthPoint`, `CostComparisonPoint`, `buildMonthlyGrowthPoints`, `buildGoldLeadSeries`, `buildCostComparisonPoints` | Turns one monthly-savings response into the series and sentences the dashboard needs. |
| `savingsMonthlyFormatters.ts` | `formatMonthLabel`, `formatSignedRupees`, `describeBuyRule` | "2010-06" becomes "Jun 2010". Anything else is returned unchanged. |
| `savingsMonthlyInputValidation.ts` | `MonthlyFormCheck`, `validateMonthlyForm` | Accepts "25,000" as well as "25000". Returns null when not a number. |

## `src/utils/savingsShared`

| File | Exports | Description |
| --- | --- | --- |
| `savingsFormatters.ts` | `formatGrams`, `formatPlainNumber`, `formatYears`, `formatMultiple`, `formatSignedPercent`, `formatRate`, `formatCompactRupees`, `describeInterest` | 15 stays "15", 12.5 stays "12.5". |

## `src/utils/shared`

| File | Exports | Description |
| --- | --- | --- |
| `aiOverviewDescription.ts` | `describeAiOverviewOutcome`, `buildAiOverviewDetailItem` | One line saying how the AI Overview of a run turned out, for the run details list. |
| `artifactFiles.ts` | `upsertArtifactFile`, `formatFileSize`, `sanitizeDownloadFileName`, `chooseDownloadMediaType`, `downloadArtifactFile` | The only kinds of file the server produces. Anything else is saved as plain text. |
| `chartDates.ts` | `parseIsoDate`, `toIsoDate`, `shiftIsoDateByDays`, `shiftIsoDateByMonths`, `calculateSpanInDays`, `formatLongDate`, `formatMonthAndYear`, `formatDayAndMonth`, `createDateTickFormatter` | Dates are handled in UTC so a user's time zone can never shift a day. |
| `chartRange.ts` | `getChartRangeOption`, `calculateRangeStartDate`, `isRangeCoveredByData`, `describeChartRange` | First date inside the range, or null when the range is unbounded. |
| `downsample.ts` | `downsampleEvenly` | Picks evenly spaced items and always keeps the first and the last, so a thinned line still starts and ends on the real data. |
| `formatters.ts` | `formatPrice`, `formatRupees`, `formatSeriesValue`, `formatBackendUnitLabel`, `formatPercent`, `formatShare`, `formatDate`, `calculatePercentChange`, `getChangeTone`, `clampPercent`, `createAxisTickFormatter` | A price in rupees, for example "₹7,512.34". |
| `retailChargeInput.ts` | `RetailChargeCheck`, `describeRetailChargeRule`, `isValidRetailChargePct`, `checkRetailChargeText` | Checks the text a user typed. Nothing is committed unless it is valid. |

## `src/utils/shared/seriesStatistics`

| File | Exports | Description |
| --- | --- | --- |
| `distribution.ts` | `buildReturnHistogram`, `DirectionCounts`, `countDirections` | How daily changes are spread, and how many days rose or fell. Percentages are numbers such as 1.25 meaning 1.25%. |
| `drawdown.ts` | `DrawdownResult`, `calculateDrawdown` | Fall from the running peak. Percentages are numbers such as 1.25 meaning 1.25%. |
| `index.ts` |  |  |
| `periodReturns.ts` | `PeriodGranularity`, `chooseReturnGranularity`, `collectPeriodCloses`, `calculatePeriodReturns` | Change per week, month, or year. Percentages are numbers such as 1.25 meaning 1.25%. |
| `seasonality.ts` | `calculateMonthOfYearAverages` | Average change by calendar month. Percentages are numbers such as 1.25 meaning 1.25%. |
| `seriesTransforms.ts` | `extractSeries`, `calculateSimpleMovingAverage`, `calculatePercentChanges`, `rebasePricePoints` | Basic series transforms: pick a series, moving average, day-to-day percent change, rebase to 100. Percentages are numbers such as 1.25 meaning 1.25%. |
| `volatility.ts` | `calculateSampleStandardDeviation`, `calculateRollingVolatility` | Rolling annualised volatility. Percentages are numbers such as 1.25 meaning 1.25%. |
| `windowStatistics.ts` | `WindowStatistics`, `calculateWindowStatistics` | Summary statistics for the visible chart window. Percentages are numbers such as 1.25 meaning 1.25%. |

## `src/views`

| File | Exports | Description |
| --- | --- | --- |
| `AnalysisView.tsx` |  | The Price analysis tab: procedure, inputs, agent progress, then the result. |
| `ForecastView.tsx` |  | The Forecast tab: procedure, inputs, agent progress, then the result. |
| `SavingsMonthlyView.tsx` |  | The Savings (Monthly) tab: procedure, form, agent progress, then the result. |
| `SavingsView.tsx` |  | The Savings (Lumpsum) tab: procedure, form, agent progress, then the result. |
| `TrendView.tsx` |  | The Trend analysis tab: procedure, inputs, agent progress, overview, then each trend period. |
