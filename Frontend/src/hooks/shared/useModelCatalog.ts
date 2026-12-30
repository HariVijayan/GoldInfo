import { useCallback, useEffect, useState } from "react";
import { describeError } from "../../api/apiErrors";
import { fetchModelCatalog } from "../../api/shared/modelCatalogApi";
import { AI_OVERVIEW_OFF_VALUE } from "../../config/shared/aiOverviewConfig";
import type { ModelCatalog, ModelCatalogState } from "../../types/shared/modelTypes";

/**
 * Picks the previous choice if it still exists, else the server default.
 * "No AI Overview" is not a model, so it is always kept.
 */
function chooseModelId(modelCatalog: ModelCatalog, previousModelId: string): string {
  if (!modelCatalog.ai_overview_enabled) return AI_OVERVIEW_OFF_VALUE;
  if (previousModelId === AI_OVERVIEW_OFF_VALUE) return previousModelId;
  const installedIds = modelCatalog.models.map((model) => model.model_id);
  if (previousModelId && installedIds.includes(previousModelId)) return previousModelId;
  if (installedIds.includes(modelCatalog.default_model_id)) return modelCatalog.default_model_id;
  return installedIds[0] ?? "";
}

export function useModelCatalog() {
  const [catalogState, setCatalogState] = useState<ModelCatalogState>("loading");
  const [modelCatalog, setModelCatalog] = useState<ModelCatalog | null>(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [selectedModelId, setSelectedModelId] = useState("");
  const [reloadCount, setReloadCount] = useState(0);

  useEffect(() => {
    const requestController = new AbortController();

    fetchModelCatalog(requestController.signal)
      .then((loadedCatalog) => {
        setModelCatalog(loadedCatalog);
        setSelectedModelId((previousModelId) => chooseModelId(loadedCatalog, previousModelId));
        setErrorMessage("");
        setCatalogState("ready");
      })
      .catch((caughtError: unknown) => {
        if (requestController.signal.aborted) return;
        setErrorMessage(
          describeError(caughtError)
        );
        setCatalogState("error");
      });

    return () => requestController.abort();
  }, [reloadCount]);

  const reloadCatalog = useCallback(() => {
    setCatalogState("loading");
    setReloadCount((currentCount) => currentCount + 1);
  }, []);

  return {
    catalogState,
    modelCatalog,
    errorMessage,
    selectedModelId,
    setSelectedModelId,
    reloadCatalog,
  };
}
