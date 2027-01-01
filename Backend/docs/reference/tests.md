# Test reference

Run with `python -m pytest` from `Backend/`. Each test name says what it checks.

## `test/api/analysis/test_analysis_router.py`

- a period is required and other fields default
- invalid requests are rejected
- the ai overview switch defaults to on and accepts off
- the plain endpoint returns statistics and the overview
- the plain endpoint answers without a model
- an unsupported period is a 400 before any work
- the stream endpoint is server sent events
- turned off the plain endpoint skips the model
- turned off the stream skips the model and still sends the result
- the stream carries the buying signal with its benchmarks

## `test/api/forecast/test_forecast_router.py`

- defaults describe a standard forecast
- invalid requests are rejected
- the ai overview switch defaults to on and accepts off
- a forecast returns statistics and the overview
- an empty request uses the defaults
- the forecast answers even when the model is down
- invalid input uses the standard error format
- turned off the forecast is delivered without a model check
- the stream endpoint sends progress files and the final response
- the stream reports a failure in the standard format

## `test/api/savings/test_savings_router.py`

- defaults and date parsing
- invalid requests are rejected
- the ai overview switch defaults to on and accepts off
- data range endpoint
- comparison returns both views and the overview
- comparison answers without a model
- a start date after the data is a 400 naming the field
- turned off the comparison is delivered without a model check
- the stream endpoint sends progress files and the final response
- a stream that fails inside the run ends with an error event

## `test/api/savings_monthly/test_savings_monthly_router.py`

- defaults
- invalid requests are rejected
- the ai overview switch defaults to on and accepts off
- monthly comparison returns both views and the overview
- monthly comparison answers without a model
- an invalid buy rule is a 400
- turned off the comparison is delivered without a model check
- the stream endpoint sends progress files and the final response

## `test/api/shared/test_request_fields.py`

- defaults are the standard charge and no model
- out of range charges are rejected
- malformed model names are rejected
- ollama style model names are accepted
- the ai overview is on by default and can be turned off

## `test/api/shared/test_run_event_stream.py`

- event format is event line then json data
- a progress event with a file yields status then artifact
- a progress event without a file yields only status
- a successful run streams progress then the standard success response
- a failed run streams the standard error response with partial files
- an unexpected bug never leaks through the stream
- the response is an uncached event stream

## `test/api/shared/test_system_router.py`

- health reports the service in the standard format
- models are listed in the standard format
- an unreachable provider is still a successful answer

## `test/api/test_api_routes.py`

- every route lives under the api prefix
- routes are unique and well formed
- known paths match the frontend mirror

## `test/api/trend/test_trend_router.py`

- the endpoint validates the threshold and answers

## `test/api/validation/test_field_rules.py`

- values of the wrong type or range are refused

## `test/api/validation/test_request_rules.py`

- every api route has rules

## `test/api/validation/test_request_validator.py`

- a bad body is a 400 before any work
- cross field rules and query parameters are checked

## `test/core/config/test_settings.py`

- defaults are safe and complete
- values come from the environment
- bad numbers fall back to the default
- bad log level and boolean fall back
- cors origins are trimmed and wildcard is refused
- only a wildcard falls back to the defaults
- settings are cached until reset
- log paths live in the log directory
- model tuning defaults
- model tuning values come from the environment
- a bad temperature falls back
- a bad keep alive falls back
- values come from the env file but real variables win
- a missing env file is not an error
- plain pairs comments and blank lines
- quotes are removed and inline comments cut
- export prefix is accepted and malformed lines are skipped
- apply sets new names and never replaces existing ones
- a missing file applies nothing
- an unreadable file applies nothing
- the project name defaults and can be changed
- the buying signal benchmarks default to the documented values
- the buying signal benchmarks come from the environment
- inconsistent benchmarks fall back to the defaults together
- benchmark consistency rule
- public server protections are on by default
- protection settings come from the environment
- the kill switch stays on only for a clear yes

## `test/core/errors/test_application_errors.py`

- message status and code have defaults per class
- status and code can be overridden per instance
- every error has a stable status and code
- model errors share one base class

## `test/core/errors/test_exception_handlers.py`

- application error uses its own status message and metadata
- error names the field to blame
- unexpected exception never leaks its message
- validation error lists each invalid field
- unknown route and wrong method use the same shape
- describe exception returns status and body for both kinds

## `test/core/llm/test_ai_overview_service.py`

- a working model produces every view
- unavailable model gives a reason and makes no model call
- a failing model gives a failed overview not an exception
- an unexpected failure is contained
- the model is sent the filled template not raw statistics
- turned off skips everything including the model check
- a prompt over the budget is logged as a warning and still sent
- figures from any view count as grounded
- an unparseable answer triggers one request per view
- invented numbers are reported in the grounding result
- progress is reported and a broken listener is ignored
- skipped overview is reported as a warning
- to dict has the documented shape
- the kill switch wins over the request

## `test/core/llm/test_llm_gateway.py`

- an available model returns its pipeline
- an unusable model is an answer not an exception
- a surprise failure is contained with a safe message
- generate returns the models text
- generate reraises model errors
- each model call is logged with its purpose

## `test/core/llm/test_model_pipelines.py`

- available model serialises every field
- catalog serialises models providers and warnings
- a pipeline exposes its descriptor and must generate text
- reasoning blocks are removed
- generate text returns cleaned text with a low temperature
- model options follow the settings
- unusable answers raise invalid response
- provider failures become application errors
- error messages do not echo provider internals
- default model comes from settings when valid
- default model falls back when unset or invalid
- model id pattern accepts ollama names and rejects junk
- describe skips embedding models and keeps text models
- list models sorts and filters
- list models reports an unreachable provider without raising
- list models survives an unexpected listing failure
- a model whose details fail is skipped with a warning
- resolve returns a pipeline for an installed model
- resolve uses the default when none is requested
- resolve failures use specific errors
- the client uses the configured timeout
- a disabled ai overview lists no models and never contacts ollama

## `test/core/llm/test_overview_prompts.py`

- system message forbids new arithmetic advice and asks for highlights
- system prompt names the project from the settings
- system prompt asks for plain text only
- combined prompt is the filled template then the answer format
- single view prompt asks for one section without a marker
- token estimate is cautious and grows with length
- each format
- trimmed percent drops pointless zeros
- an optional sentence is kept when all its values exist
- an optional sentence is dropped when a value is missing
- an optional sentence with a missing parent is dropped not an error
- a missing value outside an optional sentence reads not available
- lists repeat for every item and optional sentences work inside
- an empty list leaves nothing and a wrapping optional block can drop it
- gaps left by dropped sentences are tidied
- mistakes in a template raise instead of producing a wrong prompt
- every formatter is listed
- a date that cannot be read is left as written
- templates load from a text file

## `test/core/llm/test_overview_text.py`

- plain markers split into sections
- decorated markers are recognised
- missing or empty sections return none
- ordinary sentences are not mistaken for markers
- figures are extracted as written and as values
- fact values include nested numbers and dates but not booleans
- figures copied from the statistics are verified
- rounded figures and dropped signs are tolerated
- a made up figure is reported once
- text without numbers has nothing to check
- inline styling is removed and the words kept
- headings and label only lines are dropped
- bullets and numbered items become sentences in one paragraph
- rules quotes code fences and tables are flattened
- blank lines keep paragraphs apart and single lines join
- plain text passes through unchanged
- words with underscores and numbers are not mistaken for styling
- a rupee sign and arrows survive emoji removal
- nothing readable gives an empty string

## `test/core/logging/test_request_logging_middleware.py`

- every response gets a request id and security headers
- a good caller request id is echoed back
- inputs are logged with secrets redacted
- a body over the limit is refused with 413
- an unhandled bug still answers in the standard format
- streaming responses are not cut short
- invalid json is logged as unreadable not raised
- sensitive keys are recognised in any case
- secret values are redacted at any depth
- long strings and lists are shortened
- odd values become text and deep nesting is cut
- format for logging is compact json

## `test/core/logging/test_system_logging.py`

- lines go to systemlog txt with the request id
- configuring twice does not duplicate lines
- the level setting filters lower levels
- the file rotates by size
- an unwritable folder falls back to the console
- shutdown removes the handlers
- generated ids are unique and well formed
- a well formed caller id is kept
- malformed caller ids are replaced
- the current id can be set and restored

## `test/core/responses/test_api_response.py`

- success response has the standard shape
- success without data has an empty object
- error response defaults to one error and empty metadata
- error detail includes the field only when given
- every response carries the current request id
- json responses set status codes and encode content

## `test/core/security/test_rate_limit_middleware.py`

- runs and lookups are limited separately
- a refusal says when to retry in the standard shape
- the window slides
- a forwarded address header cannot change who is counted
- the memory of callers is bounded

## `test/core/security/test_run_slots.py`

- slots are capped and freed once

## `test/services/analysis/test_analysis_artifacts.py`

- retail dataset artifacts name the charge
- report contains request statistics and retail view
- report includes the overview when generated
- report says why there is no overview
- report lists the buying signal windows
- report says when the overview was turned off
- report without a buying signal has no such section

## `test/services/analysis/test_analysis_buying_signal.py`

- ratings follow the default benchmarks exactly
- a hair of float noise at a benchmark does not change the label
- the same gap gets the same label for every window length
- custom benchmarks change the labels
- benchmarks do not have to be symmetric
- the sentence names the label and the gap
- the full period sentence has its own wording
- a cheaper price than the average rates well
- the default benchmarks come from the settings
- the result returns the benchmarks it used so the screen can relabel
- the average excludes todays price
- windows longer than the data are left out
- a year of data reaches the one year window within the tolerance
- max adds the full period window and makes it the headline
- a period other than max has no max window
- too little data gives no windows and no headline
- the result carries the scale price and date
- a retail markup leaves the percentages unchanged
- unsorted input is handled and empty input is rejected
- the windows match the charts range buttons

## `test/services/analysis/test_analysis_overview.py`

- facts are rounded final numbers for both views
- facts leave out reference internals the model does not need
- the prompt is a written briefing with the numbers in sentences
- the buying signal is not shared with the model
- missing statistics drop their sentences instead of saying none
- the template file exists and names every view
- the real prompt fits the small model budget

## `test/services/analysis/test_analysis_service.py`

- result has statistics both views overview and files
- artifacts are listed in production order
- the report contains the written overview
- processing comes before the model check
- statistics are returned when the model is unavailable
- a model failure still returns the statistics
- unsupported periods are rejected before any download
- an invalid retail charge is rejected
- market data failure carries the files produced so far
- an unexpected bug becomes a safe analysis error
- every supported period is a plain string
- result carries the buying signal for both views
- the report lists the buying signal
- turned off returns the statistics without checking the model
- the result carries the default benchmarks for the screen
- the buying signal never reaches the model
- the run reports a start and a finish

## `test/services/analysis/test_analysis_statistics.py`

- percentage change handles a zero base
- reference is the latest observation on or before the target
- statistics of a small series are exact
- a single observation has no changes or range position
- an empty series is rejected

## `test/services/forecast/test_forecast_artifacts.py`

- the report holds request forecast retail overview and caveats
- the real run produced every forecast file in order
- the run report includes the written overview
- forecast points artifact has a row per step

## `test/services/forecast/test_forecast_overview.py`

- original facts cover all three series with finished numbers
- the path extremes are calculated here not left to the model
- retail facts are marked up and keep the same percentage
- backtest results are summarised per horizon
- a missing backtest is empty
- the prompt is a written briefing with the numbers in sentences
- without a backtest that section is left out
- the template exists
- the real prompt fits the small model budget

## `test/services/forecast/test_forecast_service.py`

- result contains the forecast history retail and overview
- interval brackets the forecast
- retail path is the original path times the multiplier
- forecast is returned when the model is unavailable
- the model is checked after the forecast is built
- invalid inputs are rejected before any download
- market data failure is a 502 with no files
- turned off returns the forecast without checking the model
- the forecast reports live progress in order
- turned off the forecast reports that no model was checked

## `test/services/forecast/test_forecasting_models.py`

- both frequency profiles are registered
- feature names match the feature frame columns
- the fast latest row matches the full feature frame
- features never use future prices
- training matrix pairs features with the next return
- too little history is rejected
- a fitted model forecasts a finite path within the return limit
- fitting without residuals skips that work
- interval bounds surround the path and widen with the horizon
- backtest compares the model with a no change guess
- backtest needs enough history

## `test/services/savings/test_savings_artifacts.py`

- timeline artifacts are named per view
- report has request views overview and caveats
- the real run listed three files with the overview in the report

## `test/services/savings/test_savings_calculations.py`

- non finite numbers become none and percent scales
- growth factor per compounding mode
- effective annual yield exceeds the nominal rate when compounding
- break even rate reproduces the target
- break even rate is none for unusable inputs
- annualized growth
- value timeline values both holdings daily
- extremes and drawdown
- volatility needs enough returns and is positive for moves
- share of days gold ahead compares growth multiples
- currency effect parts multiply into the rupee return
- calendar years chain and flag the winner
- holding periods report each window length that fits

## `test/services/savings/test_savings_overview.py`

- facts hold the final comparison numbers
- calendar year counts are calculated here
- no timeline rows are sent to the model
- retail facts show the purchase charge
- a request without calendar years is handled
- the prompt is a written briefing with the numbers in sentences
- the rolling holding periods become one sentence each
- without calendar years that sentence is dropped
- the template exists and the real prompt fits the small model budget

## `test/services/savings/test_savings_service.py`

- result has both views and the overview
- gold and savings values follow from the inputs
- the retail view pays more for the same gold
- data range reports the market window
- savings are returned when the model is unavailable
- start position moves to the next trading day with a warning
- start before the data uses the first date
- start after the data is rejected
- invalid inputs are rejected
- a start date with no trading day left is rejected
- market data failure is a 502
- caveats state the retail charge and that this is not advice
- turned off returns the comparison without checking the model
- the comparison reports live progress
- a failed comparison still carries the files reported so far

## `test/services/savings_monthly/test_monthly_artifacts.py`

- file names depend on the view
- report has request skipped months overview and caveats
- real run files come in the documented order

## `test/services/savings_monthly/test_monthly_calculations.py`

- schedule buys on the cheapest day in the window
- first trading day rule buys at the start of the window
- months before the start or after the last window are skipped with a reason
- rd values count only installments already paid
- rd values grow with interest
- portfolio timeline starts at the first payment and tracks both sides
- weekly thinning keeps the first row and one row per week
- xirr matches a known single period return
- xirr is none for unusable values
- break even rd rate reproduces the target balance
- lead extremes find the best and worst days for gold
- year end rows snapshot each calendar year

## `test/services/savings_monthly/test_monthly_overview.py`

- facts hold the final comparison numbers
- the buying rule is described in words
- year end counts are calculated here
- no installment or timeline rows are sent
- empty year ends are handled
- the prompt is a written briefing with the numbers in sentences
- the cheapest day rule is described as hindsight in the template data
- without year ends that section is left out
- the template exists and the real prompt fits the small model budget

## `test/services/savings_monthly/test_monthly_service.py`

- result has both views skipped months and the overview
- totals follow from the installments
- the retail view buys fewer grams for the same money
- results are returned when the model is unavailable
- invalid inputs are rejected
- a range without a finished buying window is rejected
- caveats warn about hindsight only for the cheapest day rule
- turned off returns the comparison without checking the model
- the monthly comparison reports live progress

## `test/services/shared/test_artifact_files.py`

- csv artifact has header rows and counts
- report values are formatted for reading
- mapping lines are indented for nested mappings
- overview section shows generated text
- overview section explains when there is no overview
- overview section says when it was turned off
- run metadata lists files in production order
- gold artifacts list every observation
- exchange rate artifact
- converted artifacts keep their columns
- report title uses the project name and is underlined

## `test/services/shared/test_conversion.py`

- gold is converted to rupees per ounce and gram
- only dates present in both series are kept
- series with no common date are rejected
- nonpositive prices are rejected
- synthetic market round trip

## `test/services/shared/test_market_data.py`

- gold history is sorted and labelled
- usd inr history uses its own ticker
- multiindex columns from newer yfinance are handled
- missing values are dropped
- bad downloads raise runtime error

## `test/services/shared/test_market_data_maintenance.py`

- startup saves every period the screens offer
- cleanup repeats on the interval and stops promptly
- one failing period does not stop the others

## `test/services/shared/test_market_data_store.py`

- a download is saved and reused exactly
- each period is saved on its own
- only a copy younger than a day is used
- a damaged copy is downloaded again
- saved rows are validated strictly
- only known periods become paths
- links are never followed
- a failed save still returns the data
- a failed download names the series and saves nothing
- cleanup removes expired copies only
- cleanup leaves files it did not write

## `test/services/shared/test_market_history_cache.py`

- history is downloaded once and reused
- failed refresh serves the old copy flagged stale
- failure without any copy raises market data unavailable
- clear forgets the copy kept for failures

## `test/services/shared/test_overview_figures.py`

- round number handles missing and non finite values
- round selected picks keys and rounds by kind
- round tree rounds floats by key name and leaves the rest

## `test/services/shared/test_retail_pricing.py`

- valid charges are returned as floats
- invalid charges are rejected
- multiplier and label
- retail datasets scale rupee prices only
- retail forecast view scales the path and keeps percentages

## `test/services/shared/test_run_progress.py`

- event carries type message and a timestamp
- event can carry an artifact
- emit hands the event to the handler and the system log
- emit without a handler still works
- a failing handler never breaks the run
- keep stores the file and reports it with its row count
- keeping a file again replaces it in place and uses a custom message
- metadata lists every file in order

## `test/services/trend/test_headline_relevance.py`

- gold market news outranks unrelated and opposite headlines

## `test/services/trend/test_trend_detection.py`

- the peak is the inference date and the trend ends the day before
- a trend that has not turned is not reported

## `test/services/trend/test_trend_news.py`

- the feed keeps only google news links inside the period
- a document type is refused and the query follows the direction

## `test/services/trend/test_trend_overview.py`

- only the top headline of each period reaches the prompt

## `test/services/trend/test_trend_service.py`

- each direction is limited and articles run by date
- earliest and latest selection and a date range
- a news outage still returns the trends
- bad options are refused

## `test/test_app.py`

- the app registers every route
- startup writes the system log with the project name
- there is no audit database any more
- cors allows the frontend origin and refuses others
- an oversized request is refused before reaching a route
- the full flow logs the inputs with the request id
- api docs are not served and addresses are not logged
- the rate limit answers 429 with cors headers
- a full server answers 429 and frees the slot afterwards
- the kill switch means ollama is never contacted

## `test/test_structure_mirror.py`

- every main file has a unit test in the same relative folder
- there are no test files for code that no longer exists
- main contains only code and test only tests
