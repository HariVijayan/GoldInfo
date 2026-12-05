import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { isAiOverview, isRecord, requireThat } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { requestJson } from "../httpClient";
import type { ForecastFrequency, ForecastResult } from "../../types/forecast/forecastTypes";

function parseForecastResult(payload: unknown): ForecastResult {
  requireThat(
    isRecord(payload) &&
      isRecord(payload.forecast) &&
      Array.isArray(payload.forecast.points) &&
      isRecord(payload.history) &&
      Array.isArray(payload.history.points) &&
      isRecord(payload.retail) &&
      isAiOverview(payload.ai_overview),
    "The server response did not contain a forecast."
  );
  return payload as unknown as ForecastResult;
}

export function requestForecast(
  horizonWeeks: number,
  frequency: ForecastFrequency,
  retailChargePct: number,
  modelId: string,
  signal: AbortSignal
): Promise<ForecastResult> {
  return requestJson(API_ROUTES.forecast, {
    method: "POST",
    body: {
      horizon_weeks: horizonWeeks,
      frequency,
      retail_charge_pct: retailChargePct,
      ...buildAiOverviewRequestFields(modelId),
    },
    signal,
    parseResult: parseForecastResult,
  });
}
