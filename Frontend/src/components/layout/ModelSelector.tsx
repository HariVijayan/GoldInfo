import { RefreshCw } from "lucide-react";
import { AI_OVERVIEW_OFF_LABEL, AI_OVERVIEW_OFF_VALUE } from "../../config/shared/aiOverviewConfig";
import { useModelSelection } from "../../hooks/shared/useModelSelection";
import type { AvailableModel } from "../../types/shared/modelTypes";
import { tr, tv, useLanguage } from "../../i18n/translate";

function formatModelOptionLabel(model: AvailableModel): string {
  return model.parameter_size ? `${model.display_name} · ${model.parameter_size}` : model.display_name;
}

function describeModelRole(model: AvailableModel): string {
  return `${model.display_name} writes the AI Overview on every tab, after the statistics are calculated. It never calculates anything itself.`;
}

/**
 * The AI model that writes the AI Overview on every tab. It lives in the
 * header so it can be changed from anywhere. It is optional: choosing
 * "No AI Overview" skips the model entirely (it is not even checked), and
 * every tab still shows its full statistics. The extra detail about the
 * selected choice is in the tooltip, to keep the header small.
 */
export function ModelSelector() {
  useLanguage();
  const { catalogState, modelCatalog, errorMessage, selectedModelId, setSelectedModelId, reloadCatalog } =
    useModelSelection();

  const models = modelCatalog?.models ?? [];
  const isOverviewOff = selectedModelId === AI_OVERVIEW_OFF_VALUE;
  const selectedModel = models.find((model) => model.model_id === selectedModelId);
  const selectionTooltip = isOverviewOff
    ? "The AI Overview is off. No model is checked or used, and every tab shows its statistics only."
    : selectedModel
      ? describeModelRole(selectedModel)
      : undefined;
  const providerProblem = modelCatalog?.providers.find((provider) => !provider.is_reachable);

  let statusMessage: string | null = null;
  if (isOverviewOff) {
    statusMessage = null; // the user chose this: nothing to warn about
  } else if (catalogState === "error") {
    statusMessage = errorMessage;
  } else if (catalogState === "ready" && models.length === 0) {
    statusMessage = providerProblem?.message ?? "No models installed. Run: ollama pull <model>";
  }

  if (modelCatalog?.ai_overview_enabled === false) {
    return (
      <div className="field header-field model-selector">
        <label className="field-label" htmlFor="header-model-select">{tr("ModelSelector.aiModel")}</label>
        <div className="field-row">
          <select id="header-model-select" className="field-input" disabled>
            <option>{tr("ModelSelector.adminDisabled")}</option>
          </select>
        </div>
      </div>
    );
  }

  return (
    <div className="field header-field model-selector"><label className="field-label" htmlFor="header-model-select">{tr("ModelSelector.aiModel")}</label><div className="field-row"><select
          id="header-model-select"
          className="field-input"
          value={selectedModelId}
          title={tv(selectionTooltip)}
          onChange={(changeEvent) => setSelectedModelId(changeEvent.target.value)}
          disabled={catalogState === "loading"}
        >{catalogState === "loading" && <option value="">{tr("ModelSelector.loadingModels")}</option>}{catalogState !== "loading" && models.length === 0 && <option value="">{tr("ModelSelector.noModelAvailable")}</option>}<option value={AI_OVERVIEW_OFF_VALUE}>{tv(AI_OVERVIEW_OFF_LABEL)}</option>{models.map((model) => (
            <option key={model.model_id} value={model.model_id}>{tv(formatModelOptionLabel(model))}</option>
          ))}</select>{catalogState !== "loading" && (
          <button
            type="button"
            className="secondary-button icon-button"
            onClick={reloadCatalog}
            aria-label={tr("ModelSelector.refreshTheModelList")}
            title={tr("ModelSelector.refreshTheModelList")}
          ><RefreshCw aria-hidden="true" /></button>
        )}</div>{statusMessage && (
        <small className="field-hint field-hint-error" role="alert">{tv(statusMessage)}</small>
      )}</div>
  );
}
