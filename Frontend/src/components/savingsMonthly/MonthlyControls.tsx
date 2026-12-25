import { Scale } from "lucide-react";
import type { FormEvent } from "react";

import { BUY_RULE_OPTIONS, MONTHLY_COMPOUNDING_OPTIONS } from "../../config/savingsMonthly/savingsMonthlyConfig";
import { RUPEE_SYMBOL } from "../../config/shared/displayLabels";
import type { MonthlyFormErrors, MonthlyFormValues } from "../../types/savingsMonthly/savingsMonthlyTypes";
import type { SavingsDataRange } from "../../types/savingsShared/savingsSharedTypes";
import { ChoiceGroup, FormTextField } from "../common/FormControls";
import { DataRangeCaption, RatePresetPicker } from "../savingsShared/SavingsFormParts";
import { tr, tv, useLanguage } from "../../i18n/translate";

type MonthlyControlsProps = {
  formValues: MonthlyFormValues;
  formErrors: MonthlyFormErrors;
  onChangeValues: (changedValues: Partial<MonthlyFormValues>) => void;
  dataRange: SavingsDataRange | null;
  dataRangeErrorMessage: string;
  onRetryDataRange: () => void;
  isRunning: boolean;
  onSubmit: () => void;
};

/** The form for the monthly comparison: start date, monthly amount, RD interest, and when gold is bought. */
export function MonthlyControls({
  formValues,
  formErrors,
  onChangeValues,
  dataRange,
  dataRangeErrorMessage,
  onRetryDataRange,
  isRunning,
  onSubmit,
}: MonthlyControlsProps) {
  useLanguage();
  const handleSubmit = (submitEvent: FormEvent) => {
    submitEvent.preventDefault();
    onSubmit();
  };

  return (
    <form className="panel savings-form" aria-label={tr("MonthlyControls.monthlySavingsSettings")} onSubmit={handleSubmit}><div className="field-grid"><FormTextField
          idPrefix="monthly"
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
          idPrefix="monthly"
          fieldName="monthlyInvestmentInr"
          label={tr("MonthlyControls.monthlyInvestment", [RUPEE_SYMBOL])}
          hint={tr("MonthlyControls.theSameAmountGoesTo")}
          value={formValues.monthlyInvestmentInr}
          error={formErrors.monthlyInvestmentInr}
          inputMode="decimal"
          disabled={isRunning}
          onChange={(event) => onChangeValues({ monthlyInvestmentInr: event.target.value })}
        /><FormTextField
          idPrefix="monthly"
          fieldName="annualInterestRatePct"
          label={tr("MonthlyControls.rdInterestRateAYear")}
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
          label={tr("MonthlyControls.rdInterestAdded")}
          options={MONTHLY_COMPOUNDING_OPTIONS}
          value={formValues.compounding}
          onChange={(compounding) => onChangeValues({ compounding })}
          disabled={isRunning}
        /><ChoiceGroup
          label={tr("common.goldBoughtOn")}
          options={BUY_RULE_OPTIONS}
          value={formValues.buyRule}
          onChange={(buyRule) => onChangeValues({ buyRule })}
          disabled={isRunning}
        /></div><div className="savings-form-footer"><DataRangeCaption dataRange={dataRange} errorMessage={dataRangeErrorMessage} onRetry={onRetryDataRange} /><button type="submit" className="primary-button" disabled={isRunning}><Scale aria-hidden="true" />{tv(isRunning ? "Comparing…" : "Compare monthly savings")}</button></div></form>
  );
}
