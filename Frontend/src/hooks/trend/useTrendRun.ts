import { useCallback, useState } from "react";
import { streamTrendAnalysis } from "../../api/trend/trendApi";
import { DEFAULT_PERIOD_VALUE } from "../../config/analysis/analysisConfig";
import type { TrendResult } from "../../types/trend/trendTypes";
import { useAbortableRun } from "../shared/useAbortableRun";
import { useModelSelection } from "../shared/useModelSelection";

const MINIMUM_THRESHOLD_PCT = 0.5;
const MAXIMUM_THRESHOLD_PCT = 25;

/** The Trend analysis tab's inputs and run. */
export function useTrendRun() {
  const { selectedModelId } = useModelSelection();
  const [selectedPeriod, setSelectedPeriod] = useState<string>(DEFAULT_PERIOD_VALUE);
  const [thresholdText, setThresholdText] = useState("");
  const run = useAbortableRun<TrendResult>();
  const { start } = run;

  const thresholdPct = thresholdText.trim() === "" ? null : Number(thresholdText);
  const thresholdError =
    thresholdPct !== null && !(thresholdPct >= MINIMUM_THRESHOLD_PCT && thresholdPct <= MAXIMUM_THRESHOLD_PCT)
      ? `Enter a number from ${MINIMUM_THRESHOLD_PCT} to ${MAXIMUM_THRESHOLD_PCT}, or leave it empty.`
      : undefined;

  const runTrendAnalysis = useCallback(() => {
    if (thresholdError) return;
    void start(({ signal, addArtifactFile, addAgentEvent }) =>
      streamTrendAnalysis(
        selectedPeriod,
        thresholdPct,
        selectedModelId,
        { onStatusEvent: addAgentEvent, onArtifactFile: addArtifactFile },
        signal
      )
    );
  }, [start, selectedPeriod, thresholdPct, thresholdError, selectedModelId]);

  return {
    run,
    runTrendAnalysis,
    selectedPeriod,
    setSelectedPeriod,
    thresholdText,
    setThresholdText,
    thresholdError,
  };
}
