/**
 * Section 9: Average change by calendar month.
 */
import type { AnalysisChartScope } from "../../types/analysis/analysisChartTypes";
import type { AnalysisDashboardModel } from "../../utils/analysis/analysisDashboardModel";
import { formatOnePercentAxis } from "../../utils/analysis/axisFormatters";
import { formatPercent } from "../../utils/shared/formatters";
import { ChartEmptyMessage, ChartPanel } from "../common/ChartParts";
import { ToneBarChart } from "../common/ToneBarChart";
import { tr, useLanguage } from "../../i18n/translate";

type SeasonalityPanelProps = { model: AnalysisDashboardModel; scope: AnalysisChartScope };

/** Average change in each calendar month. */
export function SeasonalityPanel({ model, scope }: SeasonalityPanelProps) {
  useLanguage();
  return (
    <ChartPanel
      title={tr("SeasonalityPanel.averageChangeByCalendarMonth")}
      subtitle={tr("SeasonalityPanel.showsWhetherSomeMonthsTend", [scope.seriesOption.shortLabel])}
    >{model.isSeasonalityAvailable && model.seasonalityBars.length > 0 ? (
        <ToneBarChart
          bars={model.seasonalityBars}
          seriesName="Average change"
          formatValue={formatPercent}
          formatAxisValue={formatOnePercentAxis}
          height={230}
          ariaLabel={tr("SeasonalityPanel.barChartOfAverageChange", [scope.seriesAndRange])}
        />
      ) : (
        <ChartEmptyMessage message={tr("SeasonalityPanel.thisNeedsAtLeast3")} />
      )}</ChartPanel>
  );
}
