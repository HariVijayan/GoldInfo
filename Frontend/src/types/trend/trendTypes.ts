import type { AiOverview } from "../shared/aiOverviewTypes";
import type { RunMetadata } from "../shared/artifactTypes";

export type TrendArticle = {
  title: string;
  link: string;
  publisher: string;
  published_date: string;
  confidence_pct: number;
};

export type TrendPeriod = {
  direction: "spike" | "fall";
  trend_start_date: string;
  trend_end_date: string;
  inference_date: string;
  trend_sessions: number;
  start_price: number;
  inference_price: number;
  move_pct: number;
  news_status: "found" | "none_relevant" | "unavailable";
  articles_scanned: number;
  articles: TrendArticle[];
};

export type TrendResult = {
  run_id: string;
  request: { period: string; threshold_pct: number; relevance_threshold_pct: number };
  data_start: string;
  data_end: string;
  periods_found: number;
  periods: TrendPeriod[];
  ai_overview: AiOverview;
  metadata?: RunMetadata;
};
