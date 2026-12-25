import { useEffect, useState } from "react";
import { reachedPercent } from "../../config/shared/progressConfig";
import { tr, useLanguage } from "../../i18n/translate";
import type { AgentEvent, RunStatus } from "../../types/shared/runTypes";

const TICK_MILLISECONDS = 400;
/** Between two messages the bar eases at most this far ahead of the last one. */
const MAXIMUM_CREEP = 22;

type RunProgressBarProps = { featureId: string; agentEvents: AgentEvent[]; runStatus: RunStatus };

export function RunProgressBar({ featureId, agentEvents, runStatus }: RunProgressBarProps) {
  useLanguage();
  const reached = reachedPercent(featureId, agentEvents.map((event) => event.message));
  const [shown, setShown] = useState(reached);
  const isRunning = runStatus === "running";

  useEffect(() => {
    if (!isRunning) return;
    const timer = window.setInterval(() => {
      const ceiling = Math.min(reached + MAXIMUM_CREEP, 99);
      setShown((current) => {
        // A new run starts again from the beginning.
        const from = current > ceiling ? reached : Math.max(current, reached);
        return from + (ceiling - from) * 0.04;
      });
    }, TICK_MILLISECONDS);
    return () => window.clearInterval(timer);
  }, [isRunning, reached]);

  const percent = runStatus === "success" ? 100 : Math.floor(isRunning ? Math.max(shown, reached) : reached);

  return (
    <span className={runStatus === "error" ? "run-progress is-failed" : "run-progress"}>
      <progress max={100} value={percent} aria-label={tr("AgentProgressPanel.agentProgress")} />
      <span>{percent}%</span>
    </span>
  );
}
