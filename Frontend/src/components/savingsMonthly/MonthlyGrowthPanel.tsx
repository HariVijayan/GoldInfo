/**
 * Section 2: "Value over time" (growth chart).
 */
import { useMemo } from "react";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { GOLD_LABEL } from "../../config/shared/displayLabels";
import type { MonthlyTimelinePoint } from "../../types/savingsMonthly/savingsMonthlyTypes";
import { calculateNiceAxis } from "../../utils/forecast/forecastChartData";
import { buildMonthlyGrowthPoints, type MonthlyGrowthPoint } from "../../utils/savingsMonthly/savingsMonthlyDashboardModel";
import { formatCompactRupees } from "../../utils/savingsShared/savingsFormatters";
import { calculateSpanInDays, createDateTickFormatter, formatLongDate } from "../../utils/shared/chartDates";
import { formatRupees } from "../../utils/shared/formatters";
import { ChartEmptyMessage, ChartLegend, ChartPanel, LineValueTooltip } from "../common/ChartParts";

/** Money paid in, the RD balance, and the gold portfolio over time. */
export function MonthlyGrowthPanel({ timelinePoints }: { timelinePoints: MonthlyTimelinePoint[] }) {
  const growthPoints = useMemo(() => buildMonthlyGrowthPoints(timelinePoints), [timelinePoints]);

  return (
    <ChartPanel
      title="Value over time"
      subtitle="Money paid in, the RD balance, and the gold portfolio (grams held at that day's price, plus money set aside but not yet spent)."
    >
      {timelinePoints.length >= 2 ? (
        <MonthlyGrowthChart points={growthPoints} />
      ) : (
        <ChartEmptyMessage message="Too few observations to draw a chart." />
      )}
    </ChartPanel>
  );
}

const INVESTED_NAME = "Paid in";

const RD_NAME = "RD";

function MonthlyGrowthChart({ points }: { points: MonthlyGrowthPoint[] }) {
  const yAxis = useMemo(
    () =>
      calculateNiceAxis(
        points.flatMap((point) => [point.investedInr, point.rdValue, point.goldValue])
      ),
    [points]
  );
  const formatDateTick = useMemo(
    () =>
      createDateTickFormatter(
        points.length > 1 ? calculateSpanInDays(points[0].date, points[points.length - 1].date) : 0
      ),
    [points]
  );

  return (
    <div className="chart-frame" role="img" aria-label="Money paid in, and the value of the gold and the RD, over time">
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={points} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="var(--color-border)" strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="date"
            tickFormatter={formatDateTick}
            minTickGap={56}
            tick={{ fill: "var(--color-ink-muted)", fontSize: 11 }}
            stroke="var(--color-border)"
          />
          <YAxis
            domain={yAxis.domain}
            ticks={yAxis.ticks}
            allowDataOverflow
            width={64}
            tickFormatter={formatCompactRupees}
            tick={{ fill: "var(--color-ink-muted)", fontSize: 11 }}
            stroke="var(--color-border)"
          />
          <Tooltip
            content={<LineValueTooltip formatLabel={formatLongDate} formatValue={(value) => formatRupees(value)} />}
          />
          <Line
            dataKey="investedInr"
            name={INVESTED_NAME}
            stroke="var(--color-ink-muted)"
            strokeDasharray="5 4"
            strokeWidth={1.75}
            dot={false}
            isAnimationActive={false}
          />
          <Line dataKey="rdValue" name={RD_NAME} stroke="var(--color-series-usd)" strokeWidth={2} dot={false} isAnimationActive={false} />
          <Line dataKey="goldValue" name={GOLD_LABEL} stroke="var(--color-gold)" strokeWidth={2.25} dot={false} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
      <ChartLegend
        items={[
          { label: INVESTED_NAME, colorVariable: "var(--color-ink-muted)", variant: "line" },
          { label: RD_NAME, colorVariable: "var(--color-series-usd)", variant: "line" },
          { label: GOLD_LABEL, colorVariable: "var(--color-gold)", variant: "line" },
        ]}
      />
    </div>
  );
}
