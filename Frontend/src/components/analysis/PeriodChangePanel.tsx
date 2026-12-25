/**
 * Section 7: Monthly change.
 */
import type { AnalysisChartScope } from "../../types/analysis/analysisChartTypes";
import type { AnalysisDashboardModel } from "../../utils/analysis/analysisDashboardModel";
import { formatOnePercentAxis } from "../../utils/analysis/axisFormatters";
import { formatPercent } from "../../utils/shared/formatters";
import { ChartEmptyMessage, ChartPanel } from "../common/ChartParts";
import { ToneBarChart } from "../common/ToneBarChart";
import { tr, useLanguage } from "../../i18n/translate";

const GRANULARITY_TITLES = { week: "Weekly", month: "Monthly", year: "Yearly" } as const;

type PeriodChangePanelProps = { model: AnalysisDashboardModel; scope: AnalysisChartScope };

/** Change per week, month, or year, depending on how long the range is. */
export function PeriodChangePanel({ model, scope }: PeriodChangePanelProps) {
  useLanguage();
  return (
    <ChartPanel
      title={tr("PeriodChangePanel.change", [GRANULARITY_TITLES[model.returnGranularity]])}
      subtitle={tr("PeriodChangePanel.greenBarsRoseRedBars", [scope.seriesAndRange])}
    >{model.periodReturnBars.length > 0 ? (
        <ToneBarChart
          bars={model.periodReturnBars}
          seriesName="Change"
          formatValue={formatPercent}
          formatAxisValue={formatOnePercentAxis}
          height={240}
          ariaLabel={tr("PeriodChangePanel.barChartOfLyChange", [model.returnGranularity, scope.seriesAndRange])}
        />
      ) : (
        <ChartEmptyMessage message={tr("PeriodChangePanel.notEnoughObservationsToCompare")} />
      )}</ChartPanel>
  );
}
