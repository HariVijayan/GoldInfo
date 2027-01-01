# Messages reference

Messages the code writes directly, generated from the source. `{…}` is filled in at run time. Messages built in variables elsewhere are not listed. The frontend translates these, so changing one means updating the language files.

## Progress messages

| File | Type | Message |
| --- | --- | --- |
| `core/llm/ai_overview_service.py` | `INFO` | AI Overview is turned off. Skipping the model check. |
| `core/llm/ai_overview_service.py` | `MODEL` | Statistics are final. Checking whether an AI model is available. |
| `core/llm/ai_overview_service.py` | `SUCCESS` | AI Overview written by '{…}' in {…}s. |
| `core/llm/ai_overview_service.py` | `WARNING` | AI Overview skipped. {…} The statistics are still complete. |
| `core/llm/ai_overview_service.py` | `WARNING` | {…} The statistics are still complete. |
| `services/analysis/analysis_service.py` | `INFO` | Analysis completed. |
| `services/analysis/analysis_service.py` | `START` | Price analysis started (period={…}, retail charge +{…}%) |
| `services/analysis/analysis_service.py` | `STEP` | Calculating descriptive statistics from INR-per-gram data |
| `services/analysis/analysis_service.py` | `STEP` | Comparing today's price with the average of earlier periods |
| `services/analysis/analysis_service.py` | `STEP` | Converting and aligning gold and USD/INR data |
| `services/analysis/analysis_service.py` | `STEP` | Retrieving gold futures history (period={…}) |
| `services/analysis/analysis_service.py` | `SUCCESS` | Gold and USD/INR data aligned successfully: {…} INR-per-gram observations |
| `services/analysis/analysis_service.py` | `SUCCESS` | Gold history retrieved: {…} observations, latest date={…} |
| `services/analysis/analysis_service.py` | `SUCCESS` | Historical INR-per-gram statistics calculated for the original and the retail (+{…}%) views |
| `services/analysis/analysis_service.py` | `SUCCESS` | USD/INR history retrieved: {…} observations, latest date={…} |
| `services/forecast/forecast_service.py` | `INFO` | Forecast completed. |
| `services/forecast/forecast_service.py` | `START` | Forecast started ({…} weeks, {…} steps, retail charge +{…}%) |
| `services/forecast/forecast_service.py` | `STEP` | Building the {…} training data |
| `services/forecast/forecast_service.py` | `STEP` | Converting and aligning gold and USD/INR data |
| `services/forecast/forecast_service.py` | `STEP` | Retrieving the maximum gold and USD/INR price history |
| `services/forecast/forecast_service.py` | `STEP` | Testing the method on past data (walk-forward backtest) |
| `services/forecast/forecast_service.py` | `STEP` | Training the {…} forecasting models on {…} observations |
| `services/forecast/forecast_service.py` | `SUCCESS` | Aligned {…} daily observations |
| `services/forecast/forecast_service.py` | `SUCCESS` | All statistics are final |
| `services/forecast/forecast_service.py` | `SUCCESS` | Forecast calculated for {…} {…} steps |
| `services/forecast/forecast_service.py` | `SUCCESS` | Price history retrieved: {…} gold and {…} USD/INR observations |
| `services/forecast/forecast_service.py` | `SUCCESS` | Training data ready: {…} {…} observations |
| `services/forecast/forecast_service.py` | `WARNING` | The backtest failed. The forecast is still shown without it. |
| `services/savings/savings_service.py` | `INFO` | Savings comparison completed. |
| `services/savings/savings_service.py` | `START` | Savings comparison started (start {…}, retail charge +{…}%) |
| `services/savings/savings_service.py` | `STEP` | Loading the maximum gold and USD/INR price history |
| `services/savings/savings_service.py` | `STEP` | Valuing the gold and the savings account day by day from {…} (original and retail views) |
| `services/savings/savings_service.py` | `SUCCESS` | All statistics are final |
| `services/savings/savings_service.py` | `SUCCESS` | Comparison calculated over {…} years |
| `services/savings_monthly/monthly_service.py` | `INFO` | Monthly savings comparison completed. |
| `services/savings_monthly/monthly_service.py` | `START` | Monthly savings comparison started (start {…}, retail charge +{…}%) |
| `services/savings_monthly/monthly_service.py` | `STEP` | Choosing the monthly buying days ({…}) |
| `services/savings_monthly/monthly_service.py` | `STEP` | Loading the maximum gold and USD/INR price history |
| `services/savings_monthly/monthly_service.py` | `STEP` | Valuing the gold and the recurring deposit (original and retail views) |
| `services/savings_monthly/monthly_service.py` | `SUCCESS` | All statistics are final |
| `services/savings_monthly/monthly_service.py` | `SUCCESS` | Comparison calculated |
| `services/trend/trend_service.py` | `INFO` | Trend analysis completed. |
| `services/trend/trend_service.py` | `START` | Trend analysis started ({…}, spike {…}%, fall {…}%) |
| `services/trend/trend_service.py` | `STEP` | Retrieving gold and USD/INR history ({…}) |
| `services/trend/trend_service.py` | `STEP` | Searching the news and scoring headlines for {…} trend period(s) |
| `services/trend/trend_service.py` | `SUCCESS` | Found {…} spike(s) and {…} fall(s); using {…} |
| `services/trend/trend_service.py` | `SUCCESS` | {…} INR-per-gram observations ready |
| `services/trend/trend_service.py` | `WARNING` | News could not be retrieved for {…} trend period(s) |

## Error messages

| File | Error class | Message |
| --- | --- | --- |
| `api/validation/request_validator.py` | `InputValidationError` | Invalid request. A JSON body is required. |
| `api/validation/request_validator.py` | `InputValidationError` | Invalid request. A body is not accepted. |
| `api/validation/request_validator.py` | `InputValidationError` | Invalid request. Query parameters are not accepted. |
| `api/validation/request_validator.py` | `InputValidationError` | Invalid request. The body is not valid JSON. |
| `api/validation/request_validator.py` | `InputValidationError` | Invalid request. The body must be a JSON object. |
| `api/validation/request_validator.py` | `InputValidationError` | Invalid request. This request is not recognised. |
| `api/validation/request_validator.py` | `InputValidationError` | Invalid request. {…} |
| `api/validation/request_validator.py` | `ValueError` | a key appears more than once |
| `api/validation/request_validator.py` | `ValueError` | {…} is not allowed |
| `core/llm/ai_overview_service.py` | `InvalidModelResponseError` | Model '{…}' returned no readable text for the {…} view. |
| `core/llm/model_pipelines.py` | `InvalidModelResponseError` | Model '{…}' returned a message without usable text. |
| `core/llm/model_pipelines.py` | `InvalidModelResponseError` | Model '{…}' returned a response without a message. |
| `core/llm/model_pipelines.py` | `InvalidModelResponseError` | Model '{…}' returned an empty answer. |
| `core/llm/model_pipelines.py` | `ModelPipelineError` | Model '{…}' took too long to answer. |
| `core/llm/model_pipelines.py` | `ModelPipelineError` | Ollama rejected the request for model '{…}' (HTTP {…}). |
| `core/llm/model_pipelines.py` | `ModelPipelineError` | The request to model '{…}' failed. |
| `core/llm/model_pipelines.py` | `ModelProviderUnavailableError` | Could not reach Ollama. Make sure it is running. |
| `core/llm/model_pipelines.py` | `ModelProviderUnavailableError` | Ollama could not describe model '{…}' (HTTP {…}). |
| `core/llm/model_pipelines.py` | `ModelProviderUnavailableError` | The AI Overview is disabled by the administrator. |
| `core/llm/model_pipelines.py` | `UnknownModelError` | Model '{…}' cannot generate text, so it cannot write an overview. |
| `core/llm/model_pipelines.py` | `UnknownModelError` | Model '{…}' is not installed in Ollama. Install it with: ollama pull {…} |
| `core/llm/model_pipelines.py` | `UnknownModelError` | Ollama does not have model '{…}'. |
| `core/llm/model_pipelines.py` | `UnknownModelError` | The model name is not valid. Use the name shown in the model list. |
| `core/llm/overview_prompts.py` | `PromptTemplateError` | '{…}' is not a list. |
| `core/llm/overview_prompts.py` | `PromptTemplateError` | Cannot format {…} as a number. |
| `core/llm/overview_prompts.py` | `PromptTemplateError` | The template refers to '{…}', which does not exist. |
| `core/llm/overview_prompts.py` | `PromptTemplateError` | Unknown format '{…}'. |
| `core/security/run_slots.py` | `ServerBusyError` | The server is busy. Please try again in a moment. |
| `services/analysis/analysis_buying_signal.py` | `ValueError` | A buying signal needs at least one price. |
| `services/analysis/analysis_service.py` | `AnalysisError` | The analysis could not be completed because of an internal error. Details were written to the server log. |
| `services/analysis/analysis_service.py` | `DataProcessingError` | Gold and USD/INR data could not be converted to INR per gram. {…} |
| `services/analysis/analysis_service.py` | `DataProcessingError` | The INR-per-gram statistics could not be calculated. {…} |
| `services/analysis/analysis_service.py` | `DataProcessingError` | The buying signal could not be calculated. {…} |
| `services/analysis/analysis_service.py` | `DataProcessingError` | {…} returned no usable observations. |
| `services/analysis/analysis_service.py` | `InputValidationError` | period must be one of {…}. |
| `services/analysis/analysis_service.py` | `MarketDataUnavailableError` | Gold market data could not be retrieved. {…} |
| `services/analysis/analysis_service.py` | `MarketDataUnavailableError` | USD/INR exchange-rate data could not be retrieved. {…} |
| `services/analysis/analysis_statistics.py` | `ValueError` | Cannot analyze an empty INR-per-gram observation set. |
| `services/forecast/forecast_service.py` | `ForecastError` | Data conversion failed: {…} |
| `services/forecast/forecast_service.py` | `ForecastError` | Only {…} {…} observations are available; at least {…} are required. |
| `services/forecast/forecast_service.py` | `ForecastError` | Residual estimation failed. |
| `services/forecast/forecast_service.py` | `ForecastError` | The forecast could not be completed because of an internal error. Details were written to the server log. |
| `services/forecast/forecast_service.py` | `ForecastError` | The model produced non-finite values for {…}. |
| `services/forecast/forecast_service.py` | `InputValidationError` | frequency must be one of {…}. |
| `services/forecast/forecast_service.py` | `InputValidationError` | horizon_weeks must be between 1 and {…}. |
| `services/forecast/forecast_service.py` | `MarketDataUnavailableError` | Market data retrieval failed: {…} |
| `services/forecast/forecasting_models.py` | `ValueError` | Not enough history to build features. |
| `services/savings/savings_service.py` | `InputValidationError` | The start date is too recent: at least one trading day must pass between the purchase and the latest data. |
| `services/savings/savings_service.py` | `InputValidationError` | annual_interest_rate_pct must be between 0 and {…}. |
| `services/savings/savings_service.py` | `InputValidationError` | compounding must be one of {…}. |
| `services/savings/savings_service.py` | `InputValidationError` | gold_grams must be greater than 0 and at most {…}. |
| `services/savings/savings_service.py` | `InputValidationError` | inr_savings_amount must be greater than 0 and at most {…}. |
| `services/savings/savings_service.py` | `InputValidationError` | start_date {…} is after the latest available data ({…}). |
| `services/savings/savings_service.py` | `SavingsError` | The calculation produced non-finite values. |
| `services/savings/savings_service.py` | `SavingsError` | The comparison could not be completed because of an internal error. Details were written to the server log. |
| `services/savings_monthly/monthly_service.py` | `InputValidationError` | No month in the chosen range has a finished buying window (the 1st to the {…}th). Choose an earlier start date. |
| `services/savings_monthly/monthly_service.py` | `InputValidationError` | annual_interest_rate_pct must be between 0 and {…}. |
| `services/savings_monthly/monthly_service.py` | `InputValidationError` | buy_rule must be one of {…}. |
| `services/savings_monthly/monthly_service.py` | `InputValidationError` | compounding must be one of {…}. |
| `services/savings_monthly/monthly_service.py` | `InputValidationError` | monthly_investment_inr must be greater than 0 and at most {…}. |
| `services/savings_monthly/monthly_service.py` | `SavingsError` | The comparison could not be completed because of an internal error. Details were written to the server log. |
| `services/savings_monthly/monthly_service.py` | `SavingsError` | The daily timeline does not end at the final values. |
| `services/shared/conversion.py` | `RuntimeError` | INR/ounce and INR/gram datasets have different dates. |
| `services/shared/conversion.py` | `ValueError` | Cannot build metadata for empty dataset: {…} |
| `services/shared/conversion.py` | `ValueError` | Gold and USD/INR histories have no aligned dates. |
| `services/shared/conversion.py` | `ValueError` | Invalid USD/INR exchange rate on {…}: {…} |
| `services/shared/conversion.py` | `ValueError` | Invalid gold closing price on {…}: {…} |
| `services/shared/conversion.py` | `ValueError` | {…} contains an observation with an invalid date. |
| `services/shared/conversion.py` | `ValueError` | {…} contains an observation with no closing value on {…}. |
| `services/shared/conversion.py` | `ValueError` | {…} contains duplicate observation dates. |
| `services/shared/conversion.py` | `ValueError` | {…} contains no observations. |
| `services/shared/conversion.py` | `ValueError` | {…} observations are not sorted chronologically. |
| `services/shared/market_data.py` | `RuntimeError` | Failed to retrieve {…} data: {…} |
| `services/shared/market_data.py` | `RuntimeError` | Historical data for {…} contains multiple closing-price columns. |
| `services/shared/market_data.py` | `RuntimeError` | Historical data for {…} does not contain a Close price column. |
| `services/shared/market_data.py` | `RuntimeError` | No historical data returned for ticker {…}. |
| `services/shared/market_data.py` | `RuntimeError` | No usable closing-price observations returned for {…}. |
| `services/shared/market_data_store.py` | `OSError` | {…} is a symbolic link |
| `services/shared/market_data_store.py` | `ValueError` | Unsupported history period: {…} |
| `services/shared/market_data_store.py` | `ValueError` | incomplete manifest |
| `services/shared/market_data_store.py` | `ValueError` | invalid observation on {…} |
| `services/shared/market_data_store.py` | `ValueError` | no observations for {…} |
| `services/shared/market_data_store.py` | `ValueError` | the manifest belongs to another period |
| `services/shared/market_data_store.py` | `ValueError` | unexpected columns for {…} |
| `services/shared/market_data_store.py` | `ValueError` | unexpected number of columns |
| `services/shared/market_data_store.py` | `ValueError` | unknown manifest format |
| `services/shared/market_data_store.py` | `ValueError` | {…} does not match its checksum |
| `services/shared/market_data_store.py` | `ValueError` | {…} is larger than expected |
| `services/shared/market_data_store.py` | `ValueError` | {…} is missing or is not a regular file |
| `services/shared/market_history_cache.py` | `MarketDataUnavailableError` | Market data retrieval failed: {…} |
| `services/shared/retail_pricing.py` | `ValueError` | retail_charge_pct must be a number. |
| `services/shared/retail_pricing.py` | `ValueError` | retail_charge_pct must be between {…} and {…}. |
| `services/trend/trend_news.py` | `NewsFeedError` | Google News could not be reached. |
| `services/trend/trend_news.py` | `NewsFeedError` | The news feed contained a document type declaration. |
| `services/trend/trend_news.py` | `NewsFeedError` | The news feed was larger than expected. |
| `services/trend/trend_news.py` | `NewsFeedError` | The news feed was not valid XML. |
| `services/trend/trend_service.py` | `DataProcessingError` | The prices could not be converted to INR per gram. {…} |
| `services/trend/trend_service.py` | `InputValidationError` | Choose either a period or a date range. |
| `services/trend/trend_service.py` | `InputValidationError` | The start date must be before the end date. |
| `services/trend/trend_service.py` | `InputValidationError` | There are no prices between those dates. |
| `services/trend/trend_service.py` | `InputValidationError` | limit must be from 1 to {…}. |
| `services/trend/trend_service.py` | `InputValidationError` | period must be one of {…}. |
| `services/trend/trend_service.py` | `InputValidationError` | selection must be one of {…}. |
| `services/trend/trend_service.py` | `InputValidationError` | {…} must be between {…} and {…}. |
| `services/trend/trend_service.py` | `MarketDataUnavailableError` | Market data could not be retrieved. {…} |
| `services/trend/trend_service.py` | `TrendAnalysisError` | The trend analysis could not be completed because of an internal error. Details were written to the server log. |
