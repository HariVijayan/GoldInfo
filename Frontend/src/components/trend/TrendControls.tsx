import { ChartNoAxesCombined } from "lucide-react";
import { TREND_PERIOD_OPTIONS, TREND_SELECTION_OPTIONS } from "../../config/trend/trendConfig";
import { useSavingsDataRange } from "../../hooks/savingsShared/useSavingsDataRange";
import type { useTrendRun } from "../../hooks/trend/useTrendRun";
import { ChoiceGroup, FormTextField } from "../common/FormControls";
import { tr, tv, useLanguage } from "../../i18n/translate";

type TrendControlsProps = { trend: ReturnType<typeof useTrendRun> };

/** The date range, the two thresholds, which trends to show, and the button that starts the run. */
export function TrendControls({ trend }: TrendControlsProps) {
  useLanguage();
  const { values, changeValues, errors, hasErrors, run } = trend;
  // Limits the calendars to dates that have prices. Without it they are simply unlimited.
  const { dataRange } = useSavingsDataRange();
  const field = { idPrefix: "trend", disabled: run.isRunning };

  return (
    <form
      className="panel trend-controls"
      aria-label={tr("TrendControls.trendAnalysisSettings")}
      noValidate
      onSubmit={(event) => {
        event.preventDefault();
        trend.runTrendAnalysis();
      }}
    ><ChoiceGroup
        label={tr("common.historyPeriod")}
        options={TREND_PERIOD_OPTIONS}
        value={values.period}
        onChange={(period) => changeValues({ period })}
        disabled={run.isRunning}
      /><div className="trend-fields"><FormTextField
          {...field}
          fieldName="startDate"
          type="date"
          label={tr("common.startDate")}
          hint={tr("TrendControls.emptyUsesTheOldestDate")}
          min={dataRange?.earliest_date}
          max={dataRange?.latest_date}
          value={values.startDate}
          onChange={(event) => changeValues({ startDate: event.target.value })}
        /><FormTextField
          {...field}
          fieldName="endDate"
          type="date"
          label={tr("TrendControls.endDate")}
          hint={tr("TrendControls.emptyUsesTheLatestDate")}
          min={dataRange?.earliest_date}
          max={dataRange?.latest_date}
          value={values.endDate}
          error={errors.endDate}
          onChange={(event) => changeValues({ endDate: event.target.value })}
        /><FormTextField
          {...field}
          fieldName="spikePct"
          label={tr("TrendControls.smallestSpike")}
          hint={tr("TrendControls.emptyUsesTheDefault")}
          inputMode="decimal"
          value={values.spikePct}
          error={errors.spikePct}
          onChange={(event) => changeValues({ spikePct: event.target.value })}
        /><FormTextField
          {...field}
          fieldName="fallPct"
          label={tr("TrendControls.smallestFall")}
          hint={tr("TrendControls.emptyUsesTheDefault")}
          inputMode="decimal"
          value={values.fallPct}
          error={errors.fallPct}
          onChange={(event) => changeValues({ fallPct: event.target.value })}
        /><FormTextField
          {...field}
          fieldName="limit"
          label={tr("TrendControls.howManyOfEach")}
          hint={tr("TrendControls.1To25SpikesAnd")}
          inputMode="decimal"
          value={values.limit}
          error={errors.limit}
          onChange={(event) => changeValues({ limit: event.target.value })}
        /></div><div className="trend-controls-footer"><ChoiceGroup
          label={tr("common.show")}
          options={TREND_SELECTION_OPTIONS}
          value={values.selection}
          onChange={(selection) => changeValues({ selection })}
          disabled={run.isRunning}
        /><button type="submit" className="primary-button" disabled={run.isRunning || hasErrors}><ChartNoAxesCombined aria-hidden="true" />{tv(run.isRunning ? "Analyzing…" : "Analyze trends")}</button></div></form>
  );
}
