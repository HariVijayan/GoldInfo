import { requireThat, isRecord } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { requestJson } from "../httpClient";
import type { ModelCatalog } from "../../types/shared/modelTypes";

function parseModelCatalog(payload: unknown): ModelCatalog {
  requireThat(
    isRecord(payload) &&
      Array.isArray(payload.models) &&
      Array.isArray(payload.providers) &&
      typeof payload.default_model_id === "string",
    "The server response did not contain a model list."
  );
  return payload as unknown as ModelCatalog;
}

export function fetchModelCatalog(signal: AbortSignal): Promise<ModelCatalog> {
  return requestJson(API_ROUTES.models, { signal, parseResult: parseModelCatalog });
}
