import { PROJECT_NAME } from "../config/shared/projectConfig";
import { ApiRequestError } from "./apiErrors";
import { describeFailure, readEnvelope, readFailureMetadata, readRequestId } from "./apiEnvelope";
import { readArtifactFiles } from "./apiGuards";
import { buildApiUrl, type ApiRoutePath } from "./apiRoutes";

// A run waits for the statistics and then, when a model is available, for
// the AI Overview. The wait must stay above the server's own model time limit
// (APP_MODEL_TIMEOUT_SECONDS in Backend/.env, 300 s by default) plus the time
// the statistics take, so it is 15 minutes unless VITE_REQUEST_TIMEOUT_MS in
// Frontend/.env says otherwise.
const FALLBACK_REQUEST_TIMEOUT_MS = 15 * 60_000;
const MINIMUM_REQUEST_TIMEOUT_MS = 5_000;

function resolveRequestTimeoutMs(configuredValue: unknown): number {
  const parsedValue = Number(configuredValue);
  return Number.isFinite(parsedValue) && parsedValue >= MINIMUM_REQUEST_TIMEOUT_MS
    ? parsedValue
    : FALLBACK_REQUEST_TIMEOUT_MS;
}

const DEFAULT_REQUEST_TIMEOUT_MS = resolveRequestTimeoutMs(import.meta.env.VITE_REQUEST_TIMEOUT_MS);
const LOOKUP_REQUEST_TIMEOUT_MS = 15_000;
export const STREAM_TIMEOUT_MS = DEFAULT_REQUEST_TIMEOUT_MS;

const NETWORK_ERROR_MESSAGE = `Could not reach the ${PROJECT_NAME} server. Check that the backend is running and that its address is correct.`;

type RequestOptions<Result> = {
  method?: "GET" | "POST";
  body?: unknown;
  /** The caller's signal: aborting it cancels the request silently. */
  signal: AbortSignal;
  timeoutMs?: number;
  /** Turns the response's otherData (the feature payload) into the result, or throws if it is unusable. */
  parseResult: (payload: unknown) => Result;
};

/**
 * A signal that fires when the caller aborts or the time limit passes, and
 * a way to tell the two apart. Call dispose when the request is finished.
 */
function createRequestSignal(callerSignal: AbortSignal, timeoutMs: number) {
  const controller = new AbortController();
  let hasTimedOut = false;

  const abortFromCaller = () => controller.abort(callerSignal.reason);
  if (callerSignal.aborted) abortFromCaller();
  else callerSignal.addEventListener("abort", abortFromCaller, { once: true });

  const timerId = setTimeout(() => {
    hasTimedOut = true;
    controller.abort();
  }, timeoutMs);

  return {
    signal: controller.signal,
    hasTimedOut: () => hasTimedOut,
    dispose: () => {
      clearTimeout(timerId);
      callerSignal.removeEventListener("abort", abortFromCaller);
    },
  };
}

async function sendRequest(
  routePath: ApiRoutePath,
  method: "GET" | "POST",
  body: unknown,
  requestSignal: AbortSignal
): Promise<Response> {
  return fetch(buildApiUrl(routePath), {
    method,
    headers: body === undefined ? { Accept: "application/json" } : { "Content-Type": "application/json", Accept: "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal: requestSignal,
    // The app never needs cookies or ambient credentials.
    credentials: "omit",
    cache: "no-store",
    referrerPolicy: "no-referrer",
  });
}

async function failFromResponse(response: Response): Promise<never> {
  let responseBody: unknown = null;
  try {
    responseBody = await response.json();
  } catch {
    // The error body was not JSON: the generic message below is enough.
  }
  throw new ApiRequestError(
    "http",
    describeFailure(responseBody, `The server returned an error (HTTP ${response.status}).`),
    {
      httpStatus: response.status,
      artifactFiles: readArtifactFiles(readFailureMetadata(responseBody)),
      requestId: readRequestId(responseBody),
    }
  );
}

/** Runs a request and translates every failure into an ApiRequestError. */
async function runGuardedRequest<Result>(
  routePath: ApiRoutePath,
  method: "GET" | "POST",
  body: unknown,
  callerSignal: AbortSignal,
  timeoutMs: number,
  handleResponse: (response: Response) => Promise<Result>
): Promise<Result> {
  const requestSignal = createRequestSignal(callerSignal, timeoutMs);

  try {
    const response = await sendRequest(routePath, method, body, requestSignal.signal);
    if (!response.ok) return await failFromResponse(response);
    return await handleResponse(response);
  } catch (caughtError) {
    if (callerSignal.aborted) throw caughtError; // The caller cancelled: not an error to show.
    if (caughtError instanceof ApiRequestError) throw caughtError;
    if (requestSignal.hasTimedOut()) {
      throw new ApiRequestError(
        "timeout",
        "The server took too long to answer. Please try again."
      );
    }
    throw new ApiRequestError("network", NETWORK_ERROR_MESSAGE);
  } finally {
    requestSignal.dispose();
  }
}

/** One JSON request and its parsed, checked result. */
export async function requestJson<Result>(
  routePath: ApiRoutePath,
  options: RequestOptions<Result>
): Promise<Result> {
  const method = options.method ?? "GET";
  const timeoutMs =
    options.timeoutMs ?? (method === "GET" ? LOOKUP_REQUEST_TIMEOUT_MS : DEFAULT_REQUEST_TIMEOUT_MS);

  return runGuardedRequest(routePath, method, options.body, options.signal, timeoutMs, async (response) => {
    const contentType = response.headers.get("Content-Type") ?? "";
    if (!contentType.includes("application/json")) {
      throw new ApiRequestError("unreadable-response", "The server sent a response the app cannot read.");
    }

    let responseBody: unknown;
    try {
      responseBody = await response.json();
    } catch {
      throw new ApiRequestError("unreadable-response", "The server sent a response the app cannot read.");
    }

    try {
      const envelope = readEnvelope(responseBody);
      if (!envelope.success) {
        throw new Error(describeFailure(responseBody, "The server reported a failure."));
      }
      return options.parseResult(envelope.otherData);
    } catch (parseError) {
      throw new ApiRequestError(
        "invalid-response",
        parseError instanceof Error && parseError.message
          ? parseError.message
          : "The server response was not in the expected form.",
        {
          artifactFiles: readArtifactFiles(readFailureMetadata(responseBody)),
          requestId: readRequestId(responseBody),
        }
      );
    }
  });
}

/** Opens a server-sent event stream and hands over its body reader. */
export async function openEventStream<Result>(
  routePath: ApiRoutePath,
  body: unknown,
  signal: AbortSignal,
  consumeStream: (streamBody: ReadableStream<Uint8Array>) => Promise<Result>
): Promise<Result> {
  return runGuardedRequest(routePath, "POST", body, signal, STREAM_TIMEOUT_MS, async (response) => {
    if (!response.body) {
      throw new ApiRequestError("stream", "The server did not return a readable stream.");
    }
    return consumeStream(response.body);
  });
}
