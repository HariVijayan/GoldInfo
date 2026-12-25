/**
 * Section 8: Daily moves.
 */
import type { AnalysisChartScope } from "../../types/analysis/analysisChartTypes";
import type { AnalysisDashboardModel } from "../../utils/analysis/analysisDashboardModel";
import { formatCountAxis, formatDayCount } from "../../utils/analysis/axisFormatters";
import { formatShare } from "../../utils/shared/formatters";
import { ChartEmptyMessage, ChartPanel, ChartPanelSection } from "../common/ChartParts";
import { ShareDonutChart } from "../common/ShareDonutChart";
import { ToneBarChart } from "../common/ToneBarChart";
import { tr, useLanguage } from "../../i18n/translate";

type DailyMovesPanelProps = { model: AnalysisDashboardModel; scope: AnalysisChartScope };

/** How daily changes are spread, and how many days rose or fell. */
export function DailyMovesPanel({ model, scope }: DailyMovesPanelProps) {
  useLanguage();
  const { directionCounts } = model;

  return (
    <ChartPanel title={tr("DailyMovesPanel.dailyMoves")} subtitle={scope.seriesAndRange}><div className="chart-panel-sections"><ChartPanelSection
          title={tr("DailyMovesPanel.spreadOfDailyChanges")}
          subtitle={tr("DailyMovesPanel.howManyDaysFellInto")}
        >{model.histogramBars.length > 0 ? (
            <ToneBarChart
              bars={model.histogramBars}
              seriesName="Days"
              formatValue={formatDayCount}
              formatAxisValue={formatCountAxis}
              showZeroLine={false}
              height={220}
              ariaLabel={tr("DailyMovesPanel.histogramOfDailyPercentageChanges", [scope.seriesAndRange])}
            />
          ) : (
            <ChartEmptyMessage message={tr("DailyMovesPanel.atLeast30DailyChanges")} />
          )}</ChartPanelSection><ChartPanelSection title={tr("DailyMovesPanel.upDaysAndDownDays")}><ShareDonutChart
            slices={[
              { label: tr("common.rose"), value: directionCounts.up, colorVariable: "var(--color-positive)" },
              { label: tr("common.fell"), value: directionCounts.down, colorVariable: "var(--color-negative)" },
              { label: tr("DailyMovesPanel.unchanged"), value: directionCounts.flat, colorVariable: "var(--color-ink-muted)" },
            ]}
            centerValue={formatShare(model.statistics.upDayShare, 0)}
            centerCaption="rose"
            ariaLabel={tr("DailyMovesPanel.donutChartDaysRoseFell", [directionCounts.up, directionCounts.down, directionCounts.flat])}
          /></ChartPanelSection></div></ChartPanel>
  );
}
