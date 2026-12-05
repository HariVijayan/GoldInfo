/**
 * The AI Overview every tab can carry. It is written from the final
 * statistics only, after all processing is done, and it is optional: the
 * statistics are returned whether or not a model could write it.
 */
/** "skipped" means the user turned the overview off, so no model was checked. */
export type AiOverviewStatus = "generated" | "unavailable" | "failed" | "skipped";

export type AiOverviewGrounding = {
  figures_checked: number;
  /** Numbers in the text that match no statistic. Empty when all are traceable. */
  unverified_figures: string[];
};

export type AiOverview = {
  status: AiOverviewStatus;
  model: string | null;
  provider: string | null;
  /** The written text per price view ("original", "retail"). Empty unless generated. */
  views: Record<string, string>;
  /** Why there is no overview, in words safe to show. */
  message: string | null;
  reason_code: string | null;
  duration_seconds: number | null;
  grounding: AiOverviewGrounding;
};
