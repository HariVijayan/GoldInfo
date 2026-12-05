import { AI_OVERVIEW_OFF_VALUE } from "../../config/shared/aiOverviewConfig";

export type AiOverviewRequestFields = {
  /** False tells the server not to check or use any model. */
  ai_overview_enabled: boolean;
  /** Absent means the server's default model. */
  model?: string;
};

/** What every request says about the AI Overview, from the header dropdown's choice. */
export function buildAiOverviewRequestFields(selectedModelId: string): AiOverviewRequestFields {
  if (selectedModelId === AI_OVERVIEW_OFF_VALUE) return { ai_overview_enabled: false };
  // An empty id lets the server use its default model.
  return { ai_overview_enabled: true, model: selectedModelId || undefined };
}
