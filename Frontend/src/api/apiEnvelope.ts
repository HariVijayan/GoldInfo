import type { ApiEnvelope, ApiErrorDetail } from "../types/shared/apiEnvelopeTypes";
import { isRecord } from "./apiGuards";

const MAXIMUM_ERROR_MESSAGE_LENGTH = 500;

function isErrorDetail(candidate: unknown): candidate is ApiErrorDetail {
  return isRecord(candidate) && typeof candidate.code === "string" && typeof candidate.message === "string";
}

/**
 * Checks that a parsed body has the standard response shape and returns it.
 * Throws a plain Error when it does not.
 */
export function readEnvelope(responseBody: unknown): ApiEnvelope {
  if (
    !isRecord(responseBody) ||
    typeof responseBody.success !== "boolean" ||
    !isRecord(responseBody.responseDetails) ||
    typeof responseBody.responseDetails.message !== "string" ||
    !isRecord(responseBody.otherData) ||
    !Array.isArray(responseBody.errors)
  ) {
    throw new Error("The server response was not in the expected form.");
  }
  return responseBody as unknown as ApiEnvelope;
}

/** The server's own message for a failure, else a generic line. */
export function describeFailure(responseBody: unknown, fallbackMessage: string): string {
  try {
    const envelope = readEnvelope(responseBody);
    const firstError = envelope.errors.find(isErrorDetail);
    const serverMessage = (firstError?.message ?? envelope.responseDetails.message).trim();
    if (serverMessage) return serverMessage.slice(0, MAXIMUM_ERROR_MESSAGE_LENGTH);
  } catch {
    // Not the standard shape: the fallback below is enough.
  }
  return fallbackMessage;
}

/** The request id of a response, or null when the body is not the standard shape. */
export function readRequestId(responseBody: unknown): string | null {
  try {
    return readEnvelope(responseBody).responseDetails.requestId || null;
  } catch {
    return null;
  }
}

/** The run metadata a failure may carry (files produced before it failed). */
export function readFailureMetadata(responseBody: unknown): unknown {
  try {
    return readEnvelope(responseBody).otherData.metadata;
  } catch {
    return undefined;
  }
}
