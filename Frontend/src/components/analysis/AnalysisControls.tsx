import { Search } from "lucide-react";
import { PERIOD_OPTIONS } from "../../config/analysis/analysisConfig";
import { ChoiceGroup } from "../common/FormControls";
import { tr, tv, useLanguage } from "../../i18n/translate";

type AnalysisControlsProps = {
  selectedPeriod: string;
  onSelectPeriod: (periodValue: string) => void;
  isRunning: boolean;
  canAnalyze: boolean;
  onAnalyze: () => void;
};

/** The history period and the button that starts the analysis. */
export function AnalysisControls({ selectedPeriod, onSelectPeriod, isRunning, canAnalyze, onAnalyze }: AnalysisControlsProps) {
  useLanguage();
  return (
    <section className="panel controls" aria-label={tr("AnalysisControls.analysisSettings")}><div className="control-groups"><ChoiceGroup
          label={tr("common.historyPeriod")}
          options={PERIOD_OPTIONS}
          value={selectedPeriod}
          onChange={onSelectPeriod}
          disabled={isRunning}
        /></div><button type="button" className="primary-button" onClick={onAnalyze} disabled={!canAnalyze}><Search aria-hidden="true" />{tv(isRunning ? "Analyzing…" : "Analyze")}</button></section>
  );
}
