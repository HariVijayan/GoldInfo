/**
 * Section 7: "Expected change each week/day".
 */
import type { PriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import type { ToneBarDatum } from "../../types/shared/chartTypes";
import { formatPercent } from "../../utils/shared/formatters";
import { ChartEmptyMessage, ChartPanel } from "../common/ChartParts";
import { ToneBarChart } from "../common/ToneBarChart";
import { tr, useLanguage } from "../../i18n/translate";

const formatOnePercentAxis = (tickValue: number) => `${tickValue.toFixed(1)}%`;

type PeriodChangesPanelProps = {
  seriesOption: PriceSeriesOption;
  granularity: "week" | "month" | "year";
  bars: ToneBarDatum[];
};

/** Expected change in each week, month, or year of the forecast. */
export function PeriodChangesPanel({ seriesOption, granularity, bars }: PeriodChangesPanelProps) {
  useLanguage();
  return (
    <ChartPanel
      title={tr("PeriodChangesPanel.expectedChangeEach", [granularity])}
      subtitle={tr("PeriodChangesPanel.greenBarsRiseRedBars", [seriesOption.shortLabel])}
    >{bars.length > 0 ? (
        <ToneBarChart
          bars={bars}
          seriesName="Expected change"
          formatValue={formatPercent}
          formatAxisValue={formatOnePercentAxis}
          height={230}
          ariaLabel={tr("PeriodChangesPanel.barChartOfTheExpected", [granularity, seriesOption.label])}
        />
      ) : (
        <ChartEmptyMessage message={tr("PeriodChangesPanel.theForecastIsTooShort")} />
      )}</ChartPanel>
  );
}
