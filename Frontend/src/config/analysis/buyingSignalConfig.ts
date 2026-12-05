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
  "Best means today's price is clearly cheaper than the average of that earlier period; Terrible means it is clearly " +
  "more expensive. What counts as clearly is wider for longer periods, because prices naturally swing further over " +
  "longer stretches. This compares with past prices only. It is not a prediction or advice.";
