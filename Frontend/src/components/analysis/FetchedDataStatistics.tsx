/**
 * Section 10: Statistics for all fetched data (left and right columns).
 */
import { TRADING_PERIODS_PER_YEAR } from "../../config/analysis/analysisChartConfig";
import type { AnalysisMetrics } from "../../types/analysis/analysisTypes";
import type { AnalysisDashboardModel } from "../../utils/analysis/analysisDashboardModel";
import { calculatePercentChange, formatDate, formatPercent, formatRupees, formatShare, getChangeTone } from "../../utils/shared/formatters";
import { ChartPanel } from "../common/ChartParts";
import { DashboardSection, MetricCard } from "../common/DashboardLayout";
import { tr, useLanguage } from "../../i18n/translate";

function KeyMetricsGrid({ metrics }: { metrics: AnalysisMetrics }) {
  useLanguage();
  const aboveHistoricalLowPct = calculatePercentChange(metrics.latest_price, metrics.historical_low);

  return (
    <section className="metrics-grid" aria-label={tr("FetchedDataStatistics.keyMetrics")}><MetricCard
        metricTitle="1-session change"
        metricValue={formatPercent(metrics.one_session_change_pct)}
        metricCaption={
          metrics.previous_observation_date
            ? tr("FetchedDataStatistics.vs", [formatDate(metrics.previous_observation_date)])
            : undefined
        }
        changeTone={getChangeTone(metrics.one_session_change_pct)}
      /><MetricCard
        metricTitle="7-day change"
        metricValue={formatPercent(metrics.seven_day_change_pct)}
        metricCaption={
          metrics.seven_day_reference_date
            ? tr("FetchedDataStatistics.vs", [formatDate(metrics.seven_day_reference_date)])
            : undefined
        }
        changeTone={getChangeTone(metrics.seven_day_change_pct)}
      /><MetricCard
        metricTitle="30-day change"
        metricValue={formatPercent(metrics.thirty_day_change_pct)}
        metricCaption={
          metrics.thirty_day_reference_date
            ? tr("FetchedDataStatistics.vs", [formatDate(metrics.thirty_day_reference_date)])
            : undefined
        }
        changeTone={getChangeTone(metrics.thirty_day_change_pct)}
      /><MetricCard
        metricTitle="Previous price"
        metricValue={formatRupees(metrics.previous_price)}
        metricCaption={formatDate(metrics.previous_observation_date)}
      /><MetricCard
        metricTitle="Below historical high"
        metricValue={formatShare(metrics.distance_below_high_pct, 2)}
        metricCaption={formatDate(metrics.historical_high_date)}
      /><MetricCard
        metricTitle="Above historical low"
        metricValue={formatShare(aboveHistoricalLowPct, 2)}
        metricCaption={formatDate(metrics.historical_low_date)}
      /></section>
  );
}

type WindowStatisticsPanelProps = {
  title: string;
  subtitle: string;
  model: AnalysisDashboardModel;
};

function WindowStatisticsPanel({ title, subtitle, model }: WindowStatisticsPanelProps) {
  useLanguage();
  const { statistics, directionCounts } = model;
  const changeCount = directionCounts.up + directionCounts.down + directionCounts.flat;

  return (
    <ChartPanel title={title} subtitle={subtitle} span="single"><div className="metrics-grid metrics-grid-compact"><MetricCard
          metricTitle="Change over range"
          metricValue={formatPercent(statistics.changePct)}
          metricCaption={tr("common.to", [formatDate(model.firstDate), formatDate(model.lastDate)])}
          changeTone={getChangeTone(statistics.changePct)}
        /><MetricCard
          metricTitle="Volatility"
          metricValue={formatShare(statistics.annualisedVolatilityPct, 1)}
          metricCaption={tr("FetchedDataStatistics.annualisedTradingDays", [TRADING_PERIODS_PER_YEAR])}
        /><MetricCard
          metricTitle="Deepest drawdown"
          metricValue={formatPercent(statistics.maximumDrawdownPct)}
          metricCaption={
            statistics.maximumDrawdownDate ? formatDate(statistics.maximumDrawdownDate) : tr("FetchedDataStatistics.noDecline")
          }
          changeTone={getChangeTone(statistics.maximumDrawdownPct)}
        /><MetricCard
          metricTitle="Days that rose"
          metricValue={formatShare(statistics.upDayShare, 0)}
          metricCaption={tr("FetchedDataStatistics.ofDays", [directionCounts.up, changeCount])}
        /><MetricCard
          metricTitle="Best day"
          metricValue={formatPercent(statistics.bestDay?.value)}
          metricCaption={statistics.bestDay ? formatDate(statistics.bestDay.date) : undefined}
          changeTone={getChangeTone(statistics.bestDay?.value)}
        /><MetricCard
          metricTitle="Worst day"
          metricValue={formatPercent(statistics.worstDay?.value)}
          metricCaption={statistics.worstDay ? formatDate(statistics.worstDay.date) : undefined}
          changeTone={getChangeTone(statistics.worstDay?.value)}
        /></div></ChartPanel>
  );
}

type FetchedDataStatisticsProps = {
  /** The statistics of everything that was fetched (the left column). */
  metrics: AnalysisMetrics;
  /** The chart model of the selected range (the right column). Null when charts are unavailable. */
  model: AnalysisDashboardModel | null;
  hasEnoughObservations: boolean;
  rangePhrase: string;
  seriesLabel: string;
};

/**
 * Section 10: Statistics for all fetched data. The left column is the key
 * numbers; the right column is the statistics of the selected range.
 */
export function FetchedDataStatistics({
  metrics,
  model,
  hasEnoughObservations,
  rangePhrase,
  seriesLabel,
}: FetchedDataStatisticsProps) {
  useLanguage();
  return (
    <><DashboardSection span="single"><KeyMetricsGrid metrics={metrics} /></DashboardSection>{model !== null && hasEnoughObservations && (
        <WindowStatisticsPanel title={tr("FetchedDataStatistics.statisticsFor", [rangePhrase])} subtitle={seriesLabel} model={model} />
      )}</>
  );
}
