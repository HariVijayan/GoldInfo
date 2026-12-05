/**
 * The backend accepts only a fixed list of periods (see
 * SUPPORTED_HISTORY_PERIODS in Backend/main/services/analysis/analysis_service.py)
 * and rejects anything else, so every value here must be on that list.
 */
export const PERIOD_OPTIONS = [
  { label: "1 month", value: "1mo" },
  { label: "3 months", value: "3mo" },
  { label: "6 months", value: "6mo" },
  { label: "1 year", value: "1y" },
  { label: "2 years", value: "2y" },
  { label: "5 years", value: "5y" },
  { label: "10 years", value: "10y" },
  { label: "Max", value: "max" },
] as const;

export const DEFAULT_PERIOD_VALUE = "1y";
