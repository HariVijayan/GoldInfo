import type { TrendResult } from "../../types/trend/trendTypes";
import { ApiRequestError } from "../apiErrors";
import { isAiOverview } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { streamRun, type RunStreamHandlers } from "../shared/runStream";

function readTrendResult(payload: Record<string, unknown>): TrendResult {
  if (!Array.isArray(payload.periods) || !isAiOverview(payload.ai_overview)) {
    throw new ApiRequestError("stream", "The server response did not contain a trend analysis.");
  }
  return payload as unknown as TrendResult;
}

export function streamTrendAnalysis(
  periodValue: string,
  thresholdPct: number | null,
  modelId: string,
  handlers: RunStreamHandlers,
  signal: AbortSignal
): Promise<TrendResult> {
  return streamRun({
    route: API_ROUTES.trendStream,
    body: {
      period: periodValue,
      ...(thresholdPct === null ? {} : { threshold_pct: thresholdPct }),
      ...buildAiOverviewRequestFields(modelId),
    },
    signal,
    handlers,
    runName: "The trend analysis",
    readResult: readTrendResult,
  });
}
