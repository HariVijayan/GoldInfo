/**
 * Section 4: Chart (the price history).
 */
import { useMemo, useState } from "react";
import { Area, CartesianGrid, ComposedChart, Line, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { LONG_MOVING_AVERAGE_WINDOW, SHORT_MOVING_AVERAGE_WINDOW } from "../../config/analysis/analysisChartConfig";
import type { PriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import type { AnalysisChartScope } from "../../types/analysis/analysisChartTypes";
import type { PriceChartPoint } from "../../types/shared/chartTypes";
import type { AnalysisDashboardModel } from "../../utils/analysis/analysisDashboardModel";
import { buildPriceLegendItems, chooseExtremeLabelSides, LONG_AVERAGE_NAME, PRICE_NAME, SHORT_AVERAGE_NAME } from "../../utils/analysis/priceChartLayout";
import { calculateNiceAxis } from "../../utils/forecast/forecastChartData";
import { calculateSpanInDays, createDateTickFormatter, formatLongDate } from "../../utils/shared/chartDates";
import { createAxisTickFormatter, formatSeriesValue } from "../../utils/shared/formatters";
import { ChartLegend, ChartPanel, LineValueTooltip } from "../common/ChartParts";

type PriceHistoryPanelProps = { model: AnalysisDashboardModel; scope: AnalysisChartScope };

/** The main price chart, with switches for the two moving averages. */
export function PriceHistoryPanel({ model, scope }: PriceHistoryPanelProps) {
  const [showShortAverage, setShowShortAverage] = useState(true);
  const [showLongAverage, setShowLongAverage] = useState(false);

  const priceToggles = (
    <div className="toggle-group">
      <label className="toggle-option">
        <input
          type="checkbox"
          checked={showShortAverage && model.hasShortAverage}
          disabled={!model.hasShortAverage}
          onChange={(changeEvent) => setShowShortAverage(changeEvent.target.checked)}
        />
        {SHORT_MOVING_AVERAGE_WINDOW}-day average
      </label>
      <label className="toggle-option">
        <input
          type="checkbox"
          checked={showLongAverage && model.hasLongAverage}
          disabled={!model.hasLongAverage}
          onChange={(changeEvent) => setShowLongAverage(changeEvent.target.checked)}
        />
        {LONG_MOVING_AVERAGE_WINDOW}-day average
      </label>
    </div>
  );

  return (
    <ChartPanel
      title={scope.seriesOption.label}
      subtitle={`Daily closing price over ${scope.rangePhrase}.`}
      controls={priceToggles}
    >
      <PriceHistoryChart
        chartPoints={model.priceChartPoints}
        seriesOption={scope.seriesOption}
        windowHigh={model.windowHigh}
        windowLow={model.windowLow}
        showShortAverage={showShortAverage && model.hasShortAverage}
        showLongAverage={showLongAverage && model.hasLongAverage}
      />
    </ChartPanel>
  );
}

type PriceHistoryChartProps = {
  chartPoints: PriceChartPoint[];
  seriesOption: PriceSeriesOption;
  windowHigh: number;
  windowLow: number;
  showShortAverage: boolean;
  showLongAverage: boolean;
};

function PriceHistoryChart({
  chartPoints,
  seriesOption,
  windowHigh,
  windowLow,
  showShortAverage,
  showLongAverage,
}: PriceHistoryChartProps) {
  const yAxis = useMemo(
    () =>
      calculateNiceAxis(
        chartPoints.flatMap((chartPoint) => [
          chartPoint.price,
          ...(showShortAverage && chartPoint.shortAverage !== undefined
            ? [chartPoint.shortAverage]
            : []),
          ...(showLongAverage && chartPoint.longAverage !== undefined
            ? [chartPoint.longAverage]
            : []),
        ])
      ),
    [chartPoints, showShortAverage, showLongAverage]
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

  const formatAxisTick = useMemo(
    () => createAxisTickFormatter(yAxis.tickStep, seriesOption.valuePrefix),
    [yAxis.tickStep, seriesOption.valuePrefix]
  );

  const labelSides = useMemo(() => chooseExtremeLabelSides(chartPoints), [chartPoints]);
  const legendItems = buildPriceLegendItems(seriesOption, showShortAverage, showLongAverage);

  const referenceLabelStyle = { fill: "var(--color-ink-muted)", fontSize: 11 };

  return (
    <div
      className="chart-frame"
      role="img"
      aria-label={`Line chart of ${seriesOption.label}, from a high of ${formatSeriesValue(
        seriesOption,
        windowHigh
      )} to a low of ${formatSeriesValue(seriesOption, windowLow)}`}
    >
      <ResponsiveContainer width="100%" height={340}>
        <ComposedChart data={chartPoints} margin={{ top: 12, right: 12, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="var(--color-border)" strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="date"
            tickFormatter={formatDateTick}
            minTickGap={56}
            tick={{ fill: "var(--color-ink-muted)", fontSize: 12 }}
            stroke="var(--color-border)"
          />
          <YAxis
            domain={yAxis.domain}
            ticks={yAxis.ticks}
            allowDataOverflow
            width={68}
            tickFormatter={formatAxisTick}
            tick={{ fill: "var(--color-ink-muted)", fontSize: 12 }}
            stroke="var(--color-border)"
          />
          <Tooltip
            content={
              <LineValueTooltip
                formatLabel={formatLongDate}
                formatValue={(value) => formatSeriesValue(seriesOption, value)}
              />
            }
          />
          <ReferenceLine
            y={windowHigh}
            stroke="var(--color-positive)"
            strokeDasharray="2 4"
            strokeOpacity={0.7}
            label={{
              value: `High ${formatSeriesValue(seriesOption, windowHigh)}`,
              position: `insideTop${labelSides.high}`,
              ...referenceLabelStyle,
            }}
          />
          <ReferenceLine
            y={windowLow}
            stroke="var(--color-negative)"
            strokeDasharray="2 4"
            strokeOpacity={0.7}
            label={{
              value: `Low ${formatSeriesValue(seriesOption, windowLow)}`,
              position: `insideBottom${labelSides.low}`,
              ...referenceLabelStyle,
            }}
          />
          <Area
            type="monotone"
            dataKey="price"
            name={PRICE_NAME}
            stroke={seriesOption.colorVariable}
            strokeWidth={2}
            fill={seriesOption.colorVariable}
            fillOpacity={0.14}
            dot={false}
            isAnimationActive={false}
          />
          {showShortAverage && (
            <Line
              dataKey="shortAverage"
              name={SHORT_AVERAGE_NAME}
              stroke="var(--color-ink)"
              strokeWidth={1.4}
              strokeDasharray="5 3"
              dot={false}
              connectNulls={false}
              isAnimationActive={false}
            />
          )}
          {showLongAverage && (
            <Line
              dataKey="longAverage"
              name={LONG_AVERAGE_NAME}
              stroke="var(--color-ink-muted)"
              strokeWidth={1.4}
              strokeDasharray="2 3"
              dot={false}
              connectNulls={false}
              isAnimationActive={false}
            />
          )}
        </ComposedChart>
      </ResponsiveContainer>

      <ChartLegend items={legendItems} />
    </div>
  );
}
