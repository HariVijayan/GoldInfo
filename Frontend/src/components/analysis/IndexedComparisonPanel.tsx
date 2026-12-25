/**
 * Section 5: What moved the INR (₹) price.
 */
import { INR_LABEL } from "../../config/shared/displayLabels";
import type { AnalysisChartScope } from "../../types/analysis/analysisChartTypes";
import type { AnalysisDashboardModel } from "../../utils/analysis/analysisDashboardModel";
import { ChartPanel } from "../common/ChartParts";
import { IndexedComparisonChart } from "../common/IndexedComparisonChart";
import { tr, useLanguage } from "../../i18n/translate";

type IndexedComparisonPanelProps = { model: AnalysisDashboardModel; scope: AnalysisChartScope };

/** Gold in rupees, gold in dollars and the exchange rate, all starting at 100. */
export function IndexedComparisonPanel({ model, scope }: IndexedComparisonPanelProps) {
  useLanguage();
  return (
    <ChartPanel
      title={tr("IndexedComparisonPanel.whatMovedThePrice", [INR_LABEL])}
      subtitle={tr("IndexedComparisonPanel.everyLineStartsAt100", [scope.rangePhrase])}
    ><IndexedComparisonChart
        points={model.indexedPoints}
        ariaLabel={tr("IndexedComparisonPanel.lineChartComparingThePercentage", [scope.rangePhrase])}
      /></ChartPanel>
  );
}
