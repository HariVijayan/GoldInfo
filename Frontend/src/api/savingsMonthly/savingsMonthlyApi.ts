import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { isAiOverview, isRecord, requireThat } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { requestJson } from "../httpClient";
import type { MonthlyRequestParams, MonthlyResult } from "../../types/savingsMonthly/savingsMonthlyTypes";

function parseMonthlyResult(payload: unknown): MonthlyResult {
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
  return payload as unknown as MonthlyResult;
}

export function requestMonthlySavings(
  requestParams: MonthlyRequestParams,
  modelId: string,
  signal: AbortSignal
): Promise<MonthlyResult> {
  return requestJson(API_ROUTES.savingsMonthly, {
    method: "POST",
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
    parseResult: parseMonthlyResult,
  });
}
