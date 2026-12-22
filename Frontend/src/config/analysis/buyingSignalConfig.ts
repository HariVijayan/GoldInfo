import type { BuyingRating } from "../../types/analysis/analysisTypes";

/** The CSS class that colours each plain label. Order is best to worst. */
export const BUYING_RATING_CLASS_NAMES: Record<BuyingRating, string> = {
  Best: "rating-best",
  Good: "rating-good",
  Okay: "rating-okay",
  Bad: "rating-bad",
  Terrible: "rating-terrible",
};

export const BUYING_SIGNAL_EXPLANATION =
  "Each label compares today's price with the average price of an earlier period. Best and Good mean today's price is " +
  "cheaper than that average by at least the benchmark percentage; Bad and Terrible mean it is more expensive by at " +
  "least the benchmark; Okay is everything in between. Change the benchmarks to what you consider best or terrible and " +
  "the labels update at once. This compares with past prices only. It is not a prediction or advice.";

export const BENCHMARK_FIELDS = [
  { key: "best_pct", label: "Best", lead: "at least", tail: "cheaper than the average" },
  { key: "good_pct", label: "Good", lead: "at least", tail: "cheaper than the average" },
  { key: "bad_pct", label: "Bad", lead: "at least", tail: "pricier than the average" },
  { key: "terrible_pct", label: "Terrible", lead: "at least", tail: "pricier than the average" },
] as const;
