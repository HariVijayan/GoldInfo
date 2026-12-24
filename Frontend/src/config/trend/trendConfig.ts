import { PERIOD_OPTIONS } from "../analysis/analysisConfig";
import type { TrendSelection } from "../../types/trend/trendTypes";

export const CUSTOM_PERIOD_VALUE = "custom";

export const TREND_PERIOD_OPTIONS: { label: string; value: string }[] = [
  ...PERIOD_OPTIONS,
  { label: "Custom", value: CUSTOM_PERIOD_VALUE },
];

export const TREND_SELECTION_OPTIONS: { label: string; value: TrendSelection }[] = [
  { label: "Highest % difference", value: "largest" },
  { label: "Last trends", value: "latest" },
  { label: "First trends", value: "earliest" },
];

export const DEFAULT_TREND_LIMIT = 10;
export const MAXIMUM_TREND_LIMIT = 25;

export type TrendSortKey = "newest" | "oldest" | "highest" | "lowest";

export const TREND_SORT_OPTIONS: { label: string; value: TrendSortKey }[] = [
  { label: "Newest first", value: "newest" },
  { label: "Oldest first", value: "oldest" },
  { label: "Highest %", value: "highest" },
  { label: "Lowest %", value: "lowest" },
];
