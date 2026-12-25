import { Scale } from "lucide-react";
import type { FormEvent } from "react";

import { COMPOUNDING_OPTIONS } from "../../config/savingsShared/savingsSharedConfig";
import { RUPEE_SYMBOL } from "../../config/shared/displayLabels";
import type { SavingsFormErrors, SavingsFormValues } from "../../types/savings/savingsTypes";
import type { SavingsDataRange } from "../../types/savingsShared/savingsSharedTypes";
import { ChoiceGroup, FormTextField } from "../common/FormControls";
import { DataRangeCaption, RatePresetPicker } from "../savingsShared/SavingsFormParts";
import { tr, tv, useLanguage } from "../../i18n/translate";

type SavingsControlsProps = {
  formValues: SavingsFormValues;
  formErrors: SavingsFormErrors;
  onChangeValues: (changedValues: Partial<SavingsFormValues>) => void;
  dataRange: SavingsDataRange | null;
  dataRangeErrorMessage: string;
  onRetryDataRange: () => void;
  isRunning: boolean;
  onSubmit: () => void;
};

/** The form for the lumpsum comparison: start date, gold grams, optional savings amount, interest. */
export function SavingsControls({
  formValues,
  formErrors,
  onChangeValues,
  dataRange,
  dataRangeErrorMessage,
  onRetryDataRange,
  isRunning,
  onSubmit,
}: SavingsControlsProps) {
  useLanguage();
  const handleSubmit = (submitEvent: FormEvent) => {
    submitEvent.preventDefault();
    onSubmit();
  };

  return (
    <form className="panel savings-form" aria-label={tr("SavingsControls.savingsSettings")} onSubmit={handleSubmit}><div className="field-grid"><FormTextField
          idPrefix="savings"
          fieldName="startDate"
          type="date"
          label={tr("common.startDate")}
          hint={
            dataRange
              ? tr("common.emptyUsesTheOldestDate", [dataRange.earliest_date])
              : tr("common.emptyUsesTheOldestDate2")
          }
          value={formValues.startDate}
          error={formErrors.startDate}
          min={dataRange?.earliest_date}
          max={dataRange?.latest_date}
          disabled={isRunning}
          onChange={(event) => onChangeValues({ startDate: event.target.value })}
        /><FormTextField
          idPrefix="savings"
          fieldName="goldGrams"
          label={tr("SavingsControls.goldBoughtGrams")}
          hint={tr("SavingsControls.pricedPerGramOnThe")}
          value={formValues.goldGrams}
          error={formErrors.goldGrams}
          inputMode="decimal"
          disabled={isRunning}
          onChange={(event) => onChangeValues({ goldGrams: event.target.value })}
        /><FormTextField
          idPrefix="savings"
          fieldName="inrSavingsAmount"
          label={tr("SavingsControls.inrSavings", [RUPEE_SYMBOL])}
          hint={tr("SavingsControls.emptyUsesTheCostOf")}
          value={formValues.inrSavingsAmount}
          error={formErrors.inrSavingsAmount}
          inputMode="decimal"
          placeholder={tr("SavingsControls.sameAsTheGoldS")}
          disabled={isRunning}
          onChange={(event) => onChangeValues({ inrSavingsAmount: event.target.value })}
        /><FormTextField
          idPrefix="savings"
          fieldName="annualInterestRatePct"
          label={tr("SavingsControls.interestRateAYear")}
          hint={tr("common.oneFlatRateForThe")}
          value={formValues.annualInterestRatePct}
          error={formErrors.annualInterestRatePct}
          inputMode="decimal"
          disabled={isRunning}
          onChange={(event) => onChangeValues({ annualInterestRatePct: event.target.value })}
        /></div><div className="savings-form-options"><RatePresetPicker
          currentRateText={formValues.annualInterestRatePct}
          onPick={(ratePct) => onChangeValues({ annualInterestRatePct: String(ratePct) })}
          disabled={isRunning}
        /><ChoiceGroup
          label={tr("SavingsControls.interestAdded")}
          options={COMPOUNDING_OPTIONS}
          value={formValues.compounding}
          onChange={(compounding) => onChangeValues({ compounding })}
          disabled={isRunning}
        /></div><div className="savings-form-footer"><DataRangeCaption dataRange={dataRange} errorMessage={dataRangeErrorMessage} onRetry={onRetryDataRange} /><button type="submit" className="primary-button" disabled={isRunning}><Scale aria-hidden="true" />{tv(isRunning ? "Comparing…" : "Compare savings")}</button></div></form>
  );
}
