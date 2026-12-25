/**
 * Form parts used by both savings functions: the available date range caption and the interest rate presets.
 */
import { useId } from "react";

import { INTEREST_RATE_PRESETS_PCT } from "../../config/savingsShared/savingsSharedConfig";
import type { SavingsDataRange } from "../../types/savingsShared/savingsSharedTypes";
import { tv, trx, tr, useLanguage } from "../../i18n/translate";

type DataRangeCaptionProps = {
  dataRange: SavingsDataRange | null;
  errorMessage: string;
  onRetry: () => void;
};

/** Which dates have market data, shown under the savings forms. */
export function DataRangeCaption({ dataRange, errorMessage, onRetry }: DataRangeCaptionProps) {
  useLanguage();
  return (
    <p className="chart-toolbar-caption" aria-live="polite">{dataRange ? (
        <>{trx("SavingsFormParts.dataFromTo", [tv(dataRange.earliest_date), tv(dataRange.latest_date)])}</>
      ) : errorMessage ? (
        <>{tv(errorMessage)}{" "}<button type="button" className="link-button" onClick={onRetry}>{tr("SavingsFormParts.retry")}</button></>
      ) : (
        "Checking the available dates…"
      )}</p>
  );
}

type RatePresetPickerProps = {
  /** The rate currently typed, as text. A preset lights up when it matches. */
  currentRateText: string;
  onPick: (ratePct: number) => void;
  disabled: boolean;
};

/** Quick-pick buttons for common interest rates. */
export function RatePresetPicker({ currentRateText, onPick, disabled }: RatePresetPickerProps) {
  useLanguage();
  const labelId = useId();

  return (
    <div className="chart-toolbar-group"><span className="chart-toolbar-label" id={labelId}>{tr("SavingsFormParts.quickRates")}</span><div role="group" aria-labelledby={labelId} className="period-picker">{INTEREST_RATE_PRESETS_PCT.map((presetRate) => (
          <button
            key={presetRate}
            type="button"
            className="period-option period-option-compact"
            aria-pressed={Number(currentRateText) === presetRate}
            disabled={disabled}
            onClick={() => onPick(presetRate)}
          >{tv(presetRate)}%
          </button>
        ))}</div></div>
  );
}
