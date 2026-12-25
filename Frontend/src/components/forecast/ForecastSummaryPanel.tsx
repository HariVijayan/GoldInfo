/**
 * Section 8: "Forecast summary".
 */
import type { PriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatSeriesValue } from "../../utils/shared/formatters";
import { ChartPanel } from "../common/ChartParts";
import { MetricCard } from "../common/DashboardLayout";
import { tr, useLanguage } from "../../i18n/translate";

type ForecastSummaryPanelProps = {
  seriesOption: PriceSeriesOption;
  latestValue: number;
  anchorDate: string;
  extremes: { highest: { value: number; date: string }; lowest: { value: number; date: string } } | null;
  steps: number;
  periodName: string;
  startDate: string;
  endDate: string;
  observationsUsed: number;
  frequency: string;
  historyStart: string;
  intervalPercent: number;
};

/** The headline numbers of the forecast for the chosen price. */
export function ForecastSummaryPanel(props: ForecastSummaryPanelProps) {
  useLanguage();
  const { seriesOption, extremes } = props;

  return (
    <ChartPanel title={tr("ForecastSummaryPanel.forecastSummary")} subtitle={seriesOption.shortLabel} span="single"><div className="metrics-grid metrics-grid-compact"><MetricCard
          metricTitle="Latest actual"
          metricValue={formatSeriesValue(seriesOption, props.latestValue)}
          metricCaption={formatLongDate(props.anchorDate)}
        /><MetricCard
          metricTitle="Highest forecast point"
          metricValue={formatSeriesValue(seriesOption, extremes?.highest.value)}
          metricCaption={extremes ? formatLongDate(extremes.highest.date) : undefined}
        /><MetricCard
          metricTitle="Lowest forecast point"
          metricValue={formatSeriesValue(seriesOption, extremes?.lowest.value)}
          metricCaption={extremes ? formatLongDate(extremes.lowest.date) : undefined}
        /><MetricCard
          metricTitle="Forecast length"
          metricValue={`${props.steps} ${props.periodName}s`}
          metricCaption={tr("common.to", [formatLongDate(props.startDate), formatLongDate(props.endDate)])}
        /><MetricCard
          metricTitle="Training data"
          metricValue={props.observationsUsed.toLocaleString("en-IN")}
          metricCaption={tr("ForecastSummaryPanel.observationsFrom", [props.frequency, formatLongDate(props.historyStart)])}
        /><MetricCard
          metricTitle="Range level"
          metricValue={`${props.intervalPercent}%`}
          metricCaption={tr("ForecastSummaryPanel.shadedBandOnTheCharts")}
        /></div></ChartPanel>
  );
}
