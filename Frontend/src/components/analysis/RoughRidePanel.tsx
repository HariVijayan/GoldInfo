/**
 * Section 6: How rough the ride was.
 */
import { ROLLING_VOLATILITY_WINDOW } from "../../config/analysis/analysisChartConfig";
import type { AnalysisChartScope } from "../../types/analysis/analysisChartTypes";
import type { AnalysisDashboardModel } from "../../utils/analysis/analysisDashboardModel";
import { formatWholePercentAxis } from "../../utils/analysis/axisFormatters";
import { formatPercent, formatShare } from "../../utils/shared/formatters";
import { AreaTrendChart } from "../common/AreaTrendChart";
import { ChartEmptyMessage, ChartPanel, ChartPanelSection } from "../common/ChartParts";
import { tr, useLanguage } from "../../i18n/translate";

type RoughRidePanelProps = { model: AnalysisDashboardModel; scope: AnalysisChartScope };

/** Drawdown and volatility side by side: how far the price fell, and how jumpy it was. */
export function RoughRidePanel({ model, scope }: RoughRidePanelProps) {
  useLanguage();
  return (
    <ChartPanel title={tr("RoughRidePanel.howRoughTheRideWas")} subtitle={tr("RoughRidePanel.bothChartsShareTheSame", [scope.seriesAndRange])}><div className="chart-panel-sections"><ChartPanelSection
          title={tr("RoughRidePanel.drawdown")}
          subtitle={tr("RoughRidePanel.howFarThePriceSat", [formatPercent(
            model.statistics.maximumDrawdownPct
          )])}
        ><AreaTrendChart
            points={model.drawdownPoints}
            seriesName="Below peak"
            colorVariable="var(--color-negative)"
            baselineValue={0}
            formatValue={formatPercent}
            formatAxisValue={formatWholePercentAxis}
            height={190}
            ariaLabel={tr("RoughRidePanel.areaChartOfDrawdownFrom", [scope.seriesAndRange])}
          /></ChartPanelSection><ChartPanelSection
          title={tr("RoughRidePanel.volatility")}
          subtitle={tr("RoughRidePanel.annualisedMeasuredOverARolling", [ROLLING_VOLATILITY_WINDOW])}
        >{model.volatilityPoints.length > 1 ? (
            <AreaTrendChart
              points={model.volatilityPoints}
              seriesName="Volatility"
              colorVariable="var(--color-series-fx)"
              baselineValue={0}
              formatValue={(value) => formatShare(value, 1)}
              formatAxisValue={formatWholePercentAxis}
              height={190}
              ariaLabel={tr("RoughRidePanel.areaChartOfRollingDay", [ROLLING_VOLATILITY_WINDOW, scope.seriesAndRange])}
            />
          ) : (
            <ChartEmptyMessage
              message={tr("RoughRidePanel.volatilityNeedsAtLeastObservations", [ROLLING_VOLATILITY_WINDOW + 1])}
            />
          )}</ChartPanelSection></div></ChartPanel>
  );
}
