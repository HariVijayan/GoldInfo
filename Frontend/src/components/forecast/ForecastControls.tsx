import { Telescope } from "lucide-react";
import { FORECAST_FREQUENCY_OPTIONS, FORECAST_HORIZON_OPTIONS } from "../../config/forecast/forecastConfig";
import type { ForecastFrequency } from "../../types/forecast/forecastTypes";
import { ChoiceGroup } from "../common/FormControls";
import { tr, tv, useLanguage } from "../../i18n/translate";

type ForecastControlsProps = {
  horizonWeeks: number;
  onSelectHorizon: (horizonWeeks: number) => void;
  frequency: ForecastFrequency;
  onSelectFrequency: (frequency: ForecastFrequency) => void;
  isRunning: boolean;
  onGenerate: () => void;
};

/** How far ahead to forecast, how detailed, and the button that starts it. */
export function ForecastControls({
  horizonWeeks,
  onSelectHorizon,
  frequency,
  onSelectFrequency,
  isRunning,
  onGenerate,
}: ForecastControlsProps) {
  useLanguage();
  return (
    <section className="panel controls" aria-label={tr("ForecastControls.forecastSettings")}><div className="control-groups"><ChoiceGroup
          label={tr("ForecastControls.lookAhead")}
          options={FORECAST_HORIZON_OPTIONS}
          value={horizonWeeks}
          onChange={onSelectHorizon}
          disabled={isRunning}
        /><ChoiceGroup
          label={tr("common.detail")}
          options={FORECAST_FREQUENCY_OPTIONS}
          value={frequency}
          onChange={onSelectFrequency}
          disabled={isRunning}
        /></div><button type="button" className="primary-button" onClick={onGenerate} disabled={isRunning}><Telescope aria-hidden="true" />{tv(isRunning ? "Forecasting…" : "Generate forecast")}</button></section>
  );
}
