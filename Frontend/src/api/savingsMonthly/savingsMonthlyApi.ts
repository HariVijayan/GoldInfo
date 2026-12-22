import type { MonthlyRequestParams, MonthlyResult } from "../../types/savingsMonthly/savingsMonthlyTypes";
import { ApiRequestError } from "../apiErrors";
import { isAiOverview, isRecord } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { streamRun, type RunStreamHandlers } from "../shared/runStream";

function readMonthlyResult(payload: Record<string, unknown>): MonthlyResult {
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
  return payload as unknown as MonthlyResult;
}

export function streamMonthlySavings(
  requestParams: MonthlyRequestParams,
  modelId: string,
  handlers: RunStreamHandlers,
  signal: AbortSignal
): Promise<MonthlyResult> {
  return streamRun({
    route: API_ROUTES.savingsMonthlyStream,
    body: {
      start_date: requestParams.startDate,
      monthly_investment_inr: requestParams.monthlyInvestmentInr,
      annual_interest_rate_pct: requestParams.annualInterestRatePct,
      compounding: requestParams.compounding,
      buy_rule: requestParams.buyRule,
      retail_charge_pct: requestParams.retailChargePct,
      ...buildAiOverviewRequestFields(modelId),
    },
    signal,
    handlers,
    runName: "The comparison",
    readResult: readMonthlyResult,
  });
}
