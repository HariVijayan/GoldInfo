import type { AiOverview } from "../shared/aiOverviewTypes";
import type { RunMetadata } from "../shared/artifactTypes";

export type AnalysisMetrics = {
  unit: string;
  latest_price: number;
  latest_observation_date: string;
  previous_price: number | null;
  previous_observation_date: string | null;
  one_session_change_pct: number | null;
  seven_day_change_pct: number | null;
  seven_day_reference_date: string | null;
  thirty_day_change_pct: number | null;
  thirty_day_reference_date: string | null;
  historical_high: number;
  historical_high_date: string;
  historical_low: number;
  historical_low_date: string;
  range_position_pct: number | null;
  distance_below_high_pct: number | null;
  observation_count: number;
  period_start: string;
  period_end: string;
};

export type BuyingRating = "Best" | "Good" | "Okay" | "Bad" | "Terrible";

/**
 * How far (in percent) today's price must sit from an earlier average to earn
 * each label. Okay is everything between Good and Bad.
 */
export type BuyingBenchmarks = {
  /** At least this much cheaper than the average. */
  best_pct: number;
  /** At least this much cheaper than the average (and not Best). */
  good_pct: number;
  /** At least this much pricier than the average. */
  bad_pct: number;
  /** At least this much pricier than the average (and Bad or worse). */
  terrible_pct: number;
};

/** Today's price against the average of one earlier window, with its plain label. */
export type BuyingSignalWindow = {
  /** The short key: 1W, 2W, 3W, 1M, 2M, 3M, 6M, 9M, 1Y, 2Y, 3Y, 5Y, 10Y or MAX. */
  window: string;
  /** The window in words, for example "1 month". */
  label: string;
  window_days: number;
  observation_count: number;
  average_price: number;
  current_price: number;
  /** Today's price against the average: negative means cheaper than usual. */
  difference_pct: number;
  direction: "cheaper" | "pricier" | "level";
  rating: BuyingRating;
  /** The finished sentence, ready to show. */
  sentence: string;
};

export type BuyingSignal = {
  unit: string;
  latest_date: string;
  current_price: number;
  rating_scale: BuyingRating[];
  /** The benchmarks the server used (its defaults); the screen may relabel with the user's own. */
  benchmarks: BuyingBenchmarks;
  /** The longest window the data covers; null when the data is too short for any. */
  headline: BuyingSignalWindow | null;
  windows: BuyingSignalWindow[];
};

export type DatasetMetadata = {
  name: string;
  source: string;
  ticker: string;
  unit: string;
  requested_period: string;
  first_observation_date: string;
  last_observation_date: string;
  observation_count: number;
};

/** The aligned datasets the backend converts before analysing them. */
export type ProcessedGoldData = {
  gold_usd_per_ounce: { date: string; gold_usd_per_ounce: number }[];
  usd_inr: { date: string; inr_per_usd: number }[];
  gold_inr_per_ounce: {
    date: string;
    gold_usd_per_ounce: number;
    inr_per_usd: number;
    gold_inr_per_ounce: number;
  }[];
  gold_inr_per_gram: { date: string; gold_inr_per_ounce: number; gold_inr_per_gram: number }[];
  metadata: Record<string, DatasetMetadata>;
};

/** The retail-priced twin of the analysis and the INR datasets. */
export type AnalysisRetailView = {
  retail_charge_pct: number;
  multiplier: number;
  analysis: AnalysisMetrics;
  buying_signal: BuyingSignal;
  processed_data: Pick<ProcessedGoldData, "gold_inr_per_ounce" | "gold_inr_per_gram" | "metadata">;
};

export type AgentResult = {
  run_id: string;
  request: { period: string; [key: string]: unknown };
  analysis: AnalysisMetrics;
  buying_signal: BuyingSignal;
  ai_overview: AiOverview;
  processed_data: ProcessedGoldData | null;
  retail?: AnalysisRetailView | null;
  metadata?: RunMetadata;
};
