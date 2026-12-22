/**
 * Agent progress, shared by every function: the live steps of a run.
 */
import { useState } from "react";

import type { AgentEvent, RunStatus } from "../../types/shared/runTypes";
import { CollapsiblePanel } from "./CollapsiblePanel";

type AgentProgressPanelProps = {
  /** Which function this belongs to, so each one's panel has its own id. */
  featureId: string;
  agentEvents: AgentEvent[];
  runStatus: RunStatus;
};

/** Open while the agent works, and open after a failure so the cause is visible. */
function shouldBeExpandedFor(runStatus: RunStatus): boolean {
  return runStatus === "running" || runStatus === "error";
}

function calculateRunSeconds(agentEvents: AgentEvent[]): number | null {
  const firstTimestamp = agentEvents[0]?.timestamp;
  const lastTimestamp = agentEvents[agentEvents.length - 1]?.timestamp;
  if (!firstTimestamp || !lastTimestamp) return null;

  const elapsedMilliseconds = new Date(lastTimestamp).getTime() - new Date(firstTimestamp).getTime();
  return Number.isFinite(elapsedMilliseconds) && elapsedMilliseconds >= 0
    ? Math.round(elapsedMilliseconds / 1000)
    : null;
}

export function AgentProgressPanel({ featureId, agentEvents, runStatus }: AgentProgressPanelProps) {
  const [isExpanded, setIsExpanded] = useState(shouldBeExpandedFor(runStatus));
  const [previousRunStatus, setPreviousRunStatus] = useState(runStatus);

  // Fold the log away when a run finishes, open it when a run starts or fails.
  // Adjusting state during render avoids a flash of the old layout.
  if (previousRunStatus !== runStatus) {
    setPreviousRunStatus(runStatus);
    setIsExpanded(shouldBeExpandedFor(runStatus));
  }

  if (agentEvents.length === 0) {
    return null;
  }

  const isRunning = runStatus === "running";
  const runSeconds = calculateRunSeconds(agentEvents);
  const stepCountLabel = `${agentEvents.length} ${agentEvents.length === 1 ? "step" : "steps"}`;
  const summary =
    isRunning || runSeconds === null ? stepCountLabel : `${stepCountLabel} in ${runSeconds}s`;

  return (
    <CollapsiblePanel
      panelId={`${featureId}-agent-progress`}
      title="Agent progress"
      summary={summary}
      statusBadge={
        isRunning ? (
          <span className="badge badge-running">Working</span>
        ) : runStatus === "error" ? (
          <span className="badge badge-error">Failed</span>
        ) : (
          <span className="badge badge-success">Complete</span>
        )
      }
      isExpanded={isExpanded}
      onToggle={() => setIsExpanded((wasExpanded) => !wasExpanded)}
    >
      <ol className="timeline" aria-live="polite">
        {agentEvents.map((agentEvent, eventIndex) => {
          const isLatestEvent = eventIndex === agentEvents.length - 1;
          return (
            <li
              key={`${agentEvent.timestamp ?? "event"}-${eventIndex}`}
              className={isRunning && isLatestEvent ? "timeline-item is-active" : "timeline-item"}
            >
              <span className="timeline-type">{agentEvent.type}</span>
              <span className="timeline-message">{agentEvent.message}</span>
            </li>
          );
        })}
      </ol>
    </CollapsiblePanel>
  );
}
