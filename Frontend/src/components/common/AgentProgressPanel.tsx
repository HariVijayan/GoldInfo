/**
 * Agent progress, shared by every function: the live steps of a run.
 */
import { Activity } from "lucide-react";
import { useState } from "react";

import type { AgentEvent, RunStatus } from "../../types/shared/runTypes";
import { RunSkeleton } from "./RunSkeleton";
import { CollapsiblePanel } from "./CollapsiblePanel";
import { RunProgressBar } from "./RunProgressBar";
import { translateOr, tr, tv, useLanguage } from "../../i18n/translate";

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
  useLanguage();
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
  const stepCountLabel = tr("AgentProgressPanel.stepCount", [agentEvents.length]);
  const summary =
    isRunning || runSeconds === null ? stepCountLabel : tr("AgentProgressPanel.stepsInSeconds", [stepCountLabel, runSeconds]);

  return (
    <>
    <CollapsiblePanel
      panelId={`${featureId}-agent-progress`}
      title={<span className="panel-title"><Activity aria-hidden="true" />{tr("AgentProgressPanel.agentProgress")}</span>}
      summary={summary}
      statusBadge={
        <>
        {isRunning ? (
          <span className="badge badge-running">{tr("AgentProgressPanel.working")}</span>
        ) : runStatus === "error" ? (
          <span className="badge badge-error">{tr("AgentProgressPanel.failed")}</span>
        ) : (
          <span className="badge badge-success">{tr("AgentProgressPanel.complete")}</span>
        )}
        <RunProgressBar key={agentEvents[0]?.timestamp} featureId={featureId} agentEvents={agentEvents} runStatus={runStatus} />
        </>
      }
      isExpanded={isExpanded}
      onToggle={() => setIsExpanded((wasExpanded) => !wasExpanded)}
    ><ol className="timeline" aria-live="polite">{agentEvents.map((agentEvent, eventIndex) => {
          const isLatestEvent = eventIndex === agentEvents.length - 1;
          return (
            <li
              key={`${agentEvent.timestamp ?? "event"}-${eventIndex}`}
              className={isRunning && isLatestEvent ? "timeline-item is-active" : "timeline-item"}
            ><span className="timeline-type">{tv(agentEvent.type)}</span><span className="timeline-message">{translateOr(agentEvent.message, "fallback.step")}</span></li>
          );
        })}</ol></CollapsiblePanel>
    {isRunning && <RunSkeleton />}
    </>
  );
}
