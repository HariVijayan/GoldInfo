export type AvailableModel = {
  model_id: string;
  provider: string;
  display_name: string;
  parameter_size: string | null;
  family: string | null;
  quantization: string | null;
  size_bytes: number | null;
};

export type ProviderStatus = {
  provider: string;
  is_reachable: boolean;
  message: string;
};

export type ModelCatalog = {
  /** False when the administrator has switched the AI Overview off on the server. */
  ai_overview_enabled: boolean;
  default_model_id: string;
  models: AvailableModel[];
  providers: ProviderStatus[];
  warnings: string[];
};

export type ModelCatalogState = "loading" | "ready" | "error";
