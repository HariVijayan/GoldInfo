import type { TrendRequestFields, TrendResult } from "../../types/trend/trendTypes";
import { ApiRequestError } from "../apiErrors";
import { isAiOverview } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { streamRun, type RunStreamHandlers } from "../shared/runStream";

function readTrendResult(payload: Record<string, unknown>): TrendResult {
  if (!Array.isArray(payload.spikes) || !Array.isArray(payload.falls) || !isAiOverview(payload.ai_overview)) {
    throw new ApiRequestError("stream", "The server response did not contain a trend analysis.");
  }
  return payload as unknown as TrendResult;
}

export function streamTrendAnalysis(
  fields: TrendRequestFields,
  modelId: string,
  handlers: RunStreamHandlers,
  signal: AbortSignal
): Promise<TrendResult> {
  return streamRun({
    route: API_ROUTES.trendStream,
    body: { ...fields, ...buildAiOverviewRequestFields(modelId) },
    signal,
    handlers,
    runName: "The trend analysis",
    readResult: readTrendResult,
  });
}
