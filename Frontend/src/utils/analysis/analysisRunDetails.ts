import type { AgentResult } from "../../types/analysis/analysisTypes";
import type { RunDetailItem } from "../../types/shared/artifactTypes";
import { buildAiOverviewDetailItem } from "../shared/aiOverviewDescription";
import { formatBackendUnitLabel } from "../shared/formatters";

export function buildAnalysisRunDetails(analysisResult: AgentResult): RunDetailItem[] {
  const requestDetails = analysisResult.request;

  return [
    { label: "Run ID", value: analysisResult.run_id },
    { label: "Requested period", value: String(requestDetails.period) },
    { label: "Retail charge", value: `${String(requestDetails.retail_charge_pct ?? "N/A")}%` },
    {
      label: "Buying signal",
      value: analysisResult.buying_signal.headline
        ? `${analysisResult.buying_signal.headline.rating} (against the previous ${analysisResult.buying_signal.headline.label})`
        : "Not enough history",
    },
    buildAiOverviewDetailItem(analysisResult.ai_overview),
    { label: "Unit", value: formatBackendUnitLabel(analysisResult.analysis.unit) },
    { label: "Gold ticker", value: String(requestDetails.gold_ticker ?? "N/A") },
    { label: "Exchange rate ticker", value: String(requestDetails.fx_ticker ?? "N/A") },
    { label: "Interval", value: String(requestDetails.interval ?? "N/A") },
    { label: "Aligned observations", value: analysisResult.analysis.observation_count.toLocaleString("en-IN") },
  ];
}
