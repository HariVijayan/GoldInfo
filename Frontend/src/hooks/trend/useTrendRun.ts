import { useCallback, useState } from "react";
import { streamTrendAnalysis } from "../../api/trend/trendApi";
import { DEFAULT_PERIOD_VALUE } from "../../config/analysis/analysisConfig";
import { CUSTOM_PERIOD_VALUE, DEFAULT_TREND_LIMIT, MAXIMUM_TREND_LIMIT } from "../../config/trend/trendConfig";
import type { TrendRequestFields, TrendResult, TrendSelection } from "../../types/trend/trendTypes";
import { useAbortableRun } from "../shared/useAbortableRun";
import { useModelSelection } from "../shared/useModelSelection";

export type TrendFormValues = {
  period: string;
  startDate: string;
  endDate: string;
  spikePct: string;
  fallPct: string;
  selection: TrendSelection;
  limit: string;
};

const INITIAL_VALUES: TrendFormValues = {
  period: DEFAULT_PERIOD_VALUE,
  startDate: "",
  endDate: "",
  spikePct: "",
  fallPct: "",
  selection: "largest",
  limit: String(DEFAULT_TREND_LIMIT),
};

function percentError(text: string): string | undefined {
  if (text.trim() === "") return undefined;
  const value = Number(text);
  return Number.isFinite(value) && value > 0 ? undefined : "Enter a number above 0, or leave it empty.";
}

function validate(values: TrendFormValues) {
  const limit = Number(values.limit);
  const isCustom = values.period === CUSTOM_PERIOD_VALUE;
  let endDate: string | undefined;
  if (isCustom && !values.startDate && !values.endDate) endDate = "Pick a start date, an end date or a period.";
  // ISO dates compare correctly as text.
  else if (values.startDate && values.endDate && values.startDate >= values.endDate) {
    endDate = "The end date must be after the start date.";
  }
  return {
    endDate,
    spikePct: percentError(values.spikePct),
    fallPct: percentError(values.fallPct),
    limit:
      values.limit === "" || (Number.isInteger(limit) && limit >= 1 && limit <= MAXIMUM_TREND_LIMIT)
        ? undefined
        : `Enter a whole number from 1 to ${MAXIMUM_TREND_LIMIT}.`,
  };
}

function toRequestFields(values: TrendFormValues): TrendRequestFields {
  const range =
    values.period === CUSTOM_PERIOD_VALUE
      ? { start_date: values.startDate || undefined, end_date: values.endDate || undefined }
      : { period: values.period };
  return {
    ...range,
    spike_threshold_pct: values.spikePct.trim() ? Number(values.spikePct) : undefined,
    fall_threshold_pct: values.fallPct.trim() ? Number(values.fallPct) : undefined,
    selection: values.selection,
    limit: values.limit ? Number(values.limit) : undefined,
  };
}

/** The Trend analysis tab's inputs and run. */
export function useTrendRun() {
  const { selectedModelId } = useModelSelection();
  const [values, setValues] = useState<TrendFormValues>(INITIAL_VALUES);
  const run = useAbortableRun<TrendResult>();
  const { start } = run;

  const errors = validate(values);
  const hasErrors = Object.values(errors).some(Boolean);

  /** A period and typed dates are one choice: setting either replaces the other. */
  const changeValues = useCallback((changes: Partial<TrendFormValues>) => {
    setValues((current) => {
      const next = { ...current, ...changes };
      if (changes.startDate !== undefined || changes.endDate !== undefined) next.period = CUSTOM_PERIOD_VALUE;
      else if (changes.period !== undefined && changes.period !== CUSTOM_PERIOD_VALUE) {
        next.startDate = "";
        next.endDate = "";
      }
      return next;
    });
  }, []);

  const runTrendAnalysis = useCallback(() => {
    if (hasErrors) return;
    void start(({ signal, addArtifactFile, addAgentEvent }) =>
      streamTrendAnalysis(
        toRequestFields(values),
        selectedModelId,
        { onStatusEvent: addAgentEvent, onArtifactFile: addArtifactFile },
        signal
      )
    );
  }, [start, values, hasErrors, selectedModelId]);

  return { run, runTrendAnalysis, values, changeValues, errors, hasErrors };
}
