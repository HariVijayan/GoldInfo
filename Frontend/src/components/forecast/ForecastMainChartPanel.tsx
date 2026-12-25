/**
 * Section 2: Main chart (history, forecast and range for the chosen series).
 */
import { useMemo } from "react";
import { Area, CartesianGrid, ComposedChart, Line, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { HISTORY_SHOWN_OPTIONS } from "../../config/forecast/forecastConfig";
import type { PriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import type { ChartPoint } from "../../types/forecast/forecastTypes";
import { calculateForecastChartAxis, type ForecastChartModel } from "../../utils/forecast/forecastChartData";
import { calculateSpanInDays, createDateTickFormatter, formatLongDate } from "../../utils/shared/chartDates";
import { createAxisTickFormatter, formatSeriesValue } from "../../utils/shared/formatters";
import { ChartLegend } from "../common/ChartParts";
import { ChoiceGroup } from "../common/FormControls";
import { tv, tr, trx, useLanguage } from "../../i18n/translate";

type ForecastMainChartPanelProps = {
  seriesOption: PriceSeriesOption;
  chartModel: ForecastChartModel;
  intervalPercent: number;
  historyWeeksShown: number;
  onSelectHistoryWeeks: (historyWeeks: number) => void;
  footnote: { steps: number; frequency: string; startDate: string; endDate: string; observationsUsed: number; historyStart: string };
};

const HISTORY_OPTIONS = HISTORY_SHOWN_OPTIONS.map((option) => ({ value: option.value, label: `${option.label} back` }));

/** The forecast chart for the chosen price, with how much history to show beside it. */
export function ForecastMainChartPanel({
  seriesOption,
  chartModel,
  intervalPercent,
  historyWeeksShown,
  onSelectHistoryWeeks,
  footnote,
}: ForecastMainChartPanelProps) {
  useLanguage();
  return (
    <section className="panel chart-panel span-both" aria-label={tv(seriesOption.label)}><header className="chart-panel-header"><div className="chart-panel-titles"><h2>{tv(seriesOption.label)}</h2></div><ChoiceGroup
          ariaLabel={tr("ForecastMainChartPanel.historyShown")}
          options={HISTORY_OPTIONS}
          value={historyWeeksShown}
          onChange={onSelectHistoryWeeks}
        /></header><ForecastChart
        chartPoints={chartModel.chartPoints}
        lastHistoryDate={chartModel.lastHistoryDate}
        seriesOption={seriesOption}
        intervalPercent={intervalPercent}
      /><p className="chart-footnote">{trx("ForecastMainChartPanel.pointsFromToTrainedOn", [tv(footnote.steps), tv(footnote.frequency), tv(formatLongDate(footnote.startDate)), tv(formatLongDate(footnote.endDate)), tv(footnote.observationsUsed), tv(footnote.frequency), tv(formatLongDate(footnote.historyStart))])}</p></section>
  );
}

type ForecastChartProps = {
  chartPoints: ChartPoint[];
  lastHistoryDate: string;
  seriesOption: PriceSeriesOption;
  intervalPercent: number;
};

type ForecastTooltipProps = {
  active?: boolean;
  payload?: ReadonlyArray<{ payload: ChartPoint }>;
  seriesOption: PriceSeriesOption;
  intervalPercent: number;
};

function ForecastTooltip({ active, payload, seriesOption, intervalPercent }: ForecastTooltipProps) {
  useLanguage();
  if (!active || !payload || payload.length === 0) return null;

  const chartPoint = payload[0].payload;
  const isForecastPoint =
    chartPoint.forecastValue !== undefined && chartPoint.historyValue === undefined;

  return (
    <div className="chart-tooltip"><p className="chart-tooltip-date">{tv(formatLongDate(chartPoint.date))}</p>{isForecastPoint ? (
        <><p>{trx("ForecastMainChartPanel.forecast", [<strong>{tv(formatSeriesValue(seriesOption, chartPoint.forecastValue))}</strong>, tv(seriesOption.unitDescription)])}</p>{chartPoint.band && (
            <small>{trx("ForecastMainChartPanel.rangeTo", [tv(intervalPercent), tv(formatSeriesValue(seriesOption, chartPoint.band[0])), tv(formatSeriesValue(seriesOption, chartPoint.band[1]))])}</small>
          )}</>
      ) : (
        <p>{trx("ForecastMainChartPanel.actual", [<strong>{tv(formatSeriesValue(seriesOption, chartPoint.historyValue))}</strong>, tv(seriesOption.unitDescription)])}</p>
      )}</div>
  );
}

function ForecastChart({
  chartPoints,
  lastHistoryDate,
  seriesOption,
  intervalPercent,
}: ForecastChartProps) {
  useLanguage();
  const yAxis = useMemo(() => calculateForecastChartAxis(chartPoints), [chartPoints]);
  const formatAxisTick = useMemo(
    () => createAxisTickFormatter(yAxis.tickStep, seriesOption.valuePrefix),
    [yAxis.tickStep, seriesOption.valuePrefix]
  );
  const formatDateTick = useMemo(
    () =>
      createDateTickFormatter(
        chartPoints.length > 1
          ? calculateSpanInDays(chartPoints[0].date, chartPoints[chartPoints.length - 1].date)
          : 0
      ),
    [chartPoints]
  );

  return (
    <div
      className="chart-frame"
      role="img"
      aria-label={tr("ForecastMainChartPanel.lineChartOfActualPrices", [seriesOption.label, intervalPercent])}
    ><ResponsiveContainer width="100%" height={340}><ComposedChart data={chartPoints} margin={{ top: 12, right: 12, left: 0, bottom: 0 }}><CartesianGrid stroke="var(--color-border)" strokeDasharray="3 3" vertical={false} /><XAxis
            dataKey="date"
            tickFormatter={formatDateTick}
            minTickGap={56}
            tick={{ fill: "var(--color-ink-muted)", fontSize: 12 }}
            stroke="var(--color-border)"
          /><YAxis
            domain={yAxis.domain}
            ticks={yAxis.ticks}
            allowDataOverflow
            width={68}
            tickFormatter={formatAxisTick}
            tick={{ fill: "var(--color-ink-muted)", fontSize: 12 }}
            stroke="var(--color-border)"
          /><Tooltip
            content={<ForecastTooltip seriesOption={seriesOption} intervalPercent={intervalPercent} />}
          /><Area
            dataKey="band"
            stroke="none"
            fill="var(--color-gold)"
            fillOpacity={0.2}
            isAnimationActive={false}
            activeDot={false}
          /><ReferenceLine
            x={lastHistoryDate}
            stroke="var(--color-ink-muted)"
            strokeDasharray="2 4"
            label={{ value: tr("ForecastMainChartPanel.latestData"), position: "insideTopLeft", fill: "var(--color-ink-muted)", fontSize: 12 }}
          /><Line
            dataKey="historyValue"
            stroke="var(--color-ink)"
            strokeWidth={2}
            dot={false}
            isAnimationActive={false}
          /><Line
            dataKey="forecastValue"
            stroke="var(--color-gold)"
            strokeWidth={2.5}
            strokeDasharray="6 4"
            dot={false}
            isAnimationActive={false}
          /></ComposedChart></ResponsiveContainer><ChartLegend
        items={[
          { label: tr("ForecastMainChartPanel.actual2"), colorVariable: "var(--color-ink)", variant: "line" },
          { label: tr("tabs.forecast"), colorVariable: "var(--color-gold)", variant: "dashed" },
          { label: tr("ForecastMainChartPanel.range", [intervalPercent]), colorVariable: "var(--color-gold)", variant: "band" },
        ]}
      /></div>
  );
}
