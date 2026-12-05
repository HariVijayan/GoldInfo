import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { isAiOverview, isRecord, requireThat } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { requestJson } from "../httpClient";
import type { SavingsRequestParams, SavingsResult } from "../../types/savings/savingsTypes";

function parseSavingsResult(payload: unknown): SavingsResult {
  requireThat(
    isRecord(payload) &&
      isRecord(payload.views) &&
      isRecord(payload.views.original) &&
      isRecord(payload.views.original.summary) &&
      isRecord(payload.views.retail) &&
      isRecord(payload.views.retail.summary) &&
      isAiOverview(payload.ai_overview),
    "The server response did not contain a comparison."
  );
  return payload as unknown as SavingsResult;
}

export function requestSavingsComparison(
  requestParams: SavingsRequestParams,
  modelId: string,
  signal: AbortSignal
): Promise<SavingsResult> {
  return requestJson(API_ROUTES.savings, {
    method: "POST",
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
    parseResult: parseSavingsResult,
  });
}
