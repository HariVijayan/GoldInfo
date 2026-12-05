import type { AgentEvent, AgentResult } from "../../types/analysis/analysisTypes";
import type { ArtifactFile } from "../../types/shared/artifactTypes";
import { ApiRequestError } from "../apiErrors";
import { buildAiOverviewRequestFields } from "../shared/aiOverviewRequest";
import { describeFailure, readEnvelope, readFailureMetadata, readRequestId } from "../apiEnvelope";
import { isAiOverview, isArtifactFile, isRecord, readArtifactFiles } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { openEventStream } from "../httpClient";
import { readServerSentEvents } from "./serverSentEvents";

export type AnalysisStreamHandlers = {
  onStatusEvent: (agentEvent: AgentEvent) => void;
  onArtifactFile: (artifactFile: ArtifactFile) => void;
};

function isAgentEvent(candidate: unknown): candidate is AgentEvent {
  return isRecord(candidate) && typeof candidate.type === "string" && typeof candidate.message === "string";
}

/** Reads the stream's closing "final" event: the standard success response. */
function parseFinalResult(payload: unknown): AgentResult {
  let result: Record<string, unknown>;
  try {
    const envelope = readEnvelope(payload);
    if (!envelope.success) throw new Error();
    result = envelope.otherData;
  } catch {
    throw new ApiRequestError("stream", "The server sent an unreadable result.");
  }
  if (!isRecord(result.analysis) || !isRecord(result.buying_signal) || !isAiOverview(result.ai_overview)) {
    throw new ApiRequestError("stream", "The server response did not contain an analysis.");
  }
  return result as unknown as AgentResult;
}

/** Reads the stream's "error" event: the standard error response. */
function buildStreamError(payload: unknown): ApiRequestError {
  return new ApiRequestError("stream", describeFailure(payload, "Analysis failed."), {
    artifactFiles: readArtifactFiles(readFailureMetadata(payload)),
    requestId: readRequestId(payload),
  });
}

export function streamGoldAnalysis(
  periodValue: string,
  modelId: string,
  retailChargePct: number,
  streamHandlers: AnalysisStreamHandlers,
  signal: AbortSignal
): Promise<AgentResult> {
  const requestBody = {
    period: periodValue,
    ...buildAiOverviewRequestFields(modelId),
    retail_charge_pct: retailChargePct,
  };

  return openEventStream(API_ROUTES.analyzeStream, requestBody, signal, async (streamBody) => {
    let finalResult: AgentResult | null = null;

    await readServerSentEvents(streamBody, ({ eventName, payload }) => {
      if (eventName === "status" && isAgentEvent(payload)) {
        streamHandlers.onStatusEvent(payload);
      } else if (eventName === "artifact" && isArtifactFile(payload)) {
        streamHandlers.onArtifactFile(payload);
      } else if (eventName === "final") {
        finalResult = parseFinalResult(payload);
      } else if (eventName === "error") {
        throw buildStreamError(payload);
      }
    });

    if (!finalResult) {
      throw new ApiRequestError("stream", "The analysis ended before a result was returned. Please try again.");
    }
    return finalResult;
  });
}
