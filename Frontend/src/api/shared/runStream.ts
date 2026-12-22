import type { ArtifactFile } from "../../types/shared/artifactTypes";
import type { AgentEvent } from "../../types/shared/runTypes";
import { ApiRequestError } from "../apiErrors";
import { describeFailure, readEnvelope, readFailureMetadata, readRequestId } from "../apiEnvelope";
import { isArtifactFile, isRecord, readArtifactFiles } from "../apiGuards";
import type { ApiRoutePath } from "../apiRoutes";
import { openEventStream } from "../httpClient";
import { readServerSentEvents } from "./serverSentEvents";

export type RunStreamHandlers = {
  /** Called for every step the run reports ("Agent progress"). */
  onStatusEvent: (agentEvent: AgentEvent) => void;
  /** Called for every file the run produces, as soon as it exists. */
  onArtifactFile: (artifactFile: ArtifactFile) => void;
};

type RunStreamOptions<Result> = {
  route: ApiRoutePath;
  body: unknown;
  signal: AbortSignal;
  handlers: RunStreamHandlers;
  /** What the run is called in messages, for example "The forecast". */
  runName: string;
  /** Turns the success response's payload into the result, or throws if it is unusable. */
  readResult: (payload: Record<string, unknown>) => Result;
};

function isAgentEvent(candidate: unknown): candidate is AgentEvent {
  return isRecord(candidate) && typeof candidate.type === "string" && typeof candidate.message === "string";
}

/** The stream's "error" event is the standard error response. */
function buildStreamError(payload: unknown, runName: string): ApiRequestError {
  return new ApiRequestError("stream", describeFailure(payload, `${runName} failed.`), {
    artifactFiles: readArtifactFiles(readFailureMetadata(payload)),
    requestId: readRequestId(payload),
  });
}

/** The stream's "final" event is the standard success response. */
function readFinalPayload(payload: unknown): Record<string, unknown> {
  try {
    const envelope = readEnvelope(payload);
    if (!envelope.success) throw new Error();
    return envelope.otherData;
  } catch {
    throw new ApiRequestError("stream", "The server sent an unreadable result.");
  }
}

/**
 * Runs one function of the app (analysis, forecast, a savings comparison) over
 * a live stream: steps and files arrive while it works, and the promise
 * resolves with the finished result. Every function uses this one client.
 */
export function streamRun<Result>({
  route,
  body,
  signal,
  handlers,
  runName,
  readResult,
}: RunStreamOptions<Result>): Promise<Result> {
  return openEventStream(route, body, signal, async (streamBody) => {
    let finalPayload: Record<string, unknown> | null = null;

    await readServerSentEvents(streamBody, ({ eventName, payload }) => {
      if (eventName === "status" && isAgentEvent(payload)) {
        handlers.onStatusEvent(payload);
      } else if (eventName === "artifact" && isArtifactFile(payload)) {
        handlers.onArtifactFile(payload);
      } else if (eventName === "final") {
        finalPayload = readFinalPayload(payload);
      } else if (eventName === "error") {
        throw buildStreamError(payload, runName);
      }
    });

    if (!finalPayload) {
      throw new ApiRequestError("stream", `${runName} ended before a result was returned. Please try again.`);
    }
    return readResult(finalPayload);
  });
}
