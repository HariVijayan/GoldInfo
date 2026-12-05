import type { AiOverview } from "../../types/shared/aiOverviewTypes";
import type { RunDetailItem } from "../../types/shared/artifactTypes";

/** One line saying how the AI Overview of a run turned out, for the run details list. */
export function describeAiOverviewOutcome(aiOverview: AiOverview): string {
  if (aiOverview.status === "generated") {
    const modelName = aiOverview.model ?? "an AI model";
    const providerName = aiOverview.provider ? ` (${aiOverview.provider})` : "";
    const duration = aiOverview.duration_seconds !== null ? `, ${aiOverview.duration_seconds}s` : "";
    return `Written by ${modelName}${providerName}${duration}`;
  }
  if (aiOverview.status === "skipped") return "Turned off";
  const outcomeName = aiOverview.status === "failed" ? "Could not be written" : "Not available";
  return aiOverview.message ? `${outcomeName}: ${aiOverview.message}` : outcomeName;
}

/** The run details row every tab shows for its AI Overview. */
export function buildAiOverviewDetailItem(aiOverview: AiOverview): RunDetailItem {
  return { label: "AI Overview", value: describeAiOverviewOutcome(aiOverview) };
}
