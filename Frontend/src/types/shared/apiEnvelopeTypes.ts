/**
 * The one response format every backend endpoint uses. Mirrors
 * Backend/main/core/responses/api_response.py.
 */
export type ApiErrorDetail = {
  code: string;
  message: string;
  /** The request field to blame, when one input caused the error. */
  field?: string;
};

export type ApiResponseDetails = {
  message: string;
  code: string;
  /** Quote this when reporting a problem: it finds the request in the server log. */
  requestId: string;
  timestamp: string;
};

export type ApiEnvelope = {
  success: boolean;
  responseDetails: ApiResponseDetails;
  /** The feature's payload on success; run metadata on some failures. */
  otherData: Record<string, unknown>;
  errors: ApiErrorDetail[];
};
