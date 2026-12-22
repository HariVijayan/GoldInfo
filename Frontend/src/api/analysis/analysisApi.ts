import type { AgentResult } from "../../types/analysis/analysisTypes";
import { ApiRequestError } from "../apiErrors";
import { isAiOverview, isRecord } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { streamRun, type RunStreamHandlers } from "../shared/runStream";

function readAnalysisResult(payload: Record<string, unknown>): AgentResult {
  if (!isRecord(payload.analysis) || !isRecord(payload.buying_signal) || !isAiOverview(payload.ai_overview)) {
    throw new ApiRequestError("stream", "The server response did not contain an analysis.");
  }
  return payload as unknown as AgentResult;
}

export function streamGoldAnalysis(
  periodValue: string,
  modelId: string,
  retailChargePct: number,
  handlers: RunStreamHandlers,
  signal: AbortSignal
): Promise<AgentResult> {
  return streamRun({
    route: API_ROUTES.analyzeStream,
    body: {
      period: periodValue,
      ...buildAiOverviewRequestFields(modelId),
      retail_charge_pct: retailChargePct,
    },
    signal,
    handlers,
    runName: "The analysis",
    readResult: readAnalysisResult,
  });
}
