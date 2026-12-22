import type { ForecastFrequency, ForecastResult } from "../../types/forecast/forecastTypes";
import { ApiRequestError } from "../apiErrors";
import { isAiOverview, isRecord } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { streamRun, type RunStreamHandlers } from "../shared/runStream";

function readForecastResult(payload: Record<string, unknown>): ForecastResult {
  if (
    !isRecord(payload.forecast) ||
    !Array.isArray(payload.forecast.points) ||
    !isRecord(payload.history) ||
    !Array.isArray(payload.history.points) ||
    !isRecord(payload.retail) ||
    !isAiOverview(payload.ai_overview)
  ) {
    throw new ApiRequestError("stream", "The server response did not contain a forecast.");
  }
  return payload as unknown as ForecastResult;
}

export function streamForecast(
  horizonWeeks: number,
  frequency: ForecastFrequency,
  retailChargePct: number,
  modelId: string,
  handlers: RunStreamHandlers,
  signal: AbortSignal
): Promise<ForecastResult> {
  return streamRun({
    route: API_ROUTES.forecastStream,
    body: {
      horizon_weeks: horizonWeeks,
      frequency,
      retail_charge_pct: retailChargePct,
      ...buildAiOverviewRequestFields(modelId),
    },
    signal,
    handlers,
    runName: "The forecast",
    readResult: readForecastResult,
  });
}
