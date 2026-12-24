import { TREND_PERIOD_OPTIONS, TREND_SELECTION_OPTIONS } from "../../config/trend/trendConfig";
import { useSavingsDataRange } from "../../hooks/savingsShared/useSavingsDataRange";
import type { useTrendRun } from "../../hooks/trend/useTrendRun";
import { ChoiceGroup, FormTextField } from "../common/FormControls";

type TrendControlsProps = { trend: ReturnType<typeof useTrendRun> };

/** The date range, the two thresholds, which trends to show, and the button that starts the run. */
export function TrendControls({ trend }: TrendControlsProps) {
  const { values, changeValues, errors, hasErrors, run } = trend;
  // Limits the calendars to dates that have prices. Without it they are simply unlimited.
  const { dataRange } = useSavingsDataRange();
  const field = { idPrefix: "trend", disabled: run.isRunning };

  return (
    <form
      className="panel trend-controls"
      aria-label="Trend analysis settings"
      noValidate
      onSubmit={(event) => {
        event.preventDefault();
        trend.runTrendAnalysis();
      }}
    >
      <ChoiceGroup
        label="History period"
        options={TREND_PERIOD_OPTIONS}
        value={values.period}
        onChange={(period) => changeValues({ period })}
        disabled={run.isRunning}
      />

      <div className="trend-fields">
        <FormTextField
          {...field}
          fieldName="startDate"
          type="date"
          label="Start date"
          hint="Empty uses the oldest date."
          min={dataRange?.earliest_date}
          max={dataRange?.latest_date}
          value={values.startDate}
          onChange={(event) => changeValues({ startDate: event.target.value })}
        />
        <FormTextField
          {...field}
          fieldName="endDate"
          type="date"
          label="End date"
          hint="Empty uses the latest date."
          min={dataRange?.earliest_date}
          max={dataRange?.latest_date}
          value={values.endDate}
          error={errors.endDate}
          onChange={(event) => changeValues({ endDate: event.target.value })}
        />
        <FormTextField
          {...field}
          fieldName="spikePct"
          label="Smallest spike (%)"
          hint="Empty uses the default."
          inputMode="decimal"
          value={values.spikePct}
          error={errors.spikePct}
          onChange={(event) => changeValues({ spikePct: event.target.value })}
        />
        <FormTextField
          {...field}
          fieldName="fallPct"
          label="Smallest fall (%)"
          hint="Empty uses the default."
          inputMode="decimal"
          value={values.fallPct}
          error={errors.fallPct}
          onChange={(event) => changeValues({ fallPct: event.target.value })}
        />
        <FormTextField
          {...field}
          fieldName="limit"
          label="How many of each"
          hint="1 to 25 spikes, and as many falls."
          inputMode="decimal"
          value={values.limit}
          error={errors.limit}
          onChange={(event) => changeValues({ limit: event.target.value })}
        />
      </div>

      <div className="trend-controls-footer">
        <ChoiceGroup
          label="Show"
          options={TREND_SELECTION_OPTIONS}
          value={values.selection}
          onChange={(selection) => changeValues({ selection })}
          disabled={run.isRunning}
        />
        <button type="submit" className="primary-button" disabled={run.isRunning || hasErrors}>
          {run.isRunning ? "Analyzing…" : "Analyze trends"}
        </button>
      </div>
    </form>
  );
}
