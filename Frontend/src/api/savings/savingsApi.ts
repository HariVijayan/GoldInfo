import type { SavingsRequestParams, SavingsResult } from "../../types/savings/savingsTypes";
import { ApiRequestError } from "../apiErrors";
import { isAiOverview, isRecord } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { streamRun, type RunStreamHandlers } from "../shared/runStream";

function readSavingsResult(payload: Record<string, unknown>): SavingsResult {
  if (
    !isRecord(payload.views) ||
    !isRecord(payload.views.original) ||
    !isRecord(payload.views.original.summary) ||
    !isRecord(payload.views.retail) ||
    !isRecord(payload.views.retail.summary) ||
    !isAiOverview(payload.ai_overview)
  ) {
    throw new ApiRequestError("stream", "The server response did not contain a comparison.");
  }
  return payload as unknown as SavingsResult;
}

export function streamSavingsComparison(
  requestParams: SavingsRequestParams,
  modelId: string,
  handlers: RunStreamHandlers,
  signal: AbortSignal
): Promise<SavingsResult> {
  return streamRun({
    route: API_ROUTES.savingsStream,
    body: {
      start_date: requestParams.startDate,
      gold_grams: requestParams.goldGrams,
      inr_savings_amount: requestParams.inrSavingsAmount,
      annual_interest_rate_pct: requestParams.annualInterestRatePct,
      compounding: requestParams.compounding,
      retail_charge_pct: requestParams.retailChargePct,
      ...buildAiOverviewRequestFields(modelId),
    },
    signal,
    handlers,
    runName: "The comparison",
    readResult: readSavingsResult,
  });
}
