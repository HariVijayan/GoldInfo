/**
 * Section 6: "Expected change by the end".
 */
import type { ToneBarDatum } from "../../types/shared/chartTypes";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatPercent } from "../../utils/shared/formatters";
import { ChartPanel } from "../common/ChartParts";
import { ToneBarChart } from "../common/ToneBarChart";
import { tr, useLanguage } from "../../i18n/translate";

const formatOnePercentAxis = (tickValue: number) => `${tickValue.toFixed(1)}%`;

type EndOfHorizonPanelProps = { bars: ToneBarDatum[]; endDate: string };

/** The forecast change at the end of the horizon, for each price. */
export function EndOfHorizonPanel({ bars, endDate }: EndOfHorizonPanelProps) {
  useLanguage();
  return (
    <ChartPanel
      title={tr("EndOfHorizonPanel.expectedChangeByTheEnd")}
      subtitle={tr("EndOfHorizonPanel.forecastChangeByForEach", [formatLongDate(endDate)])}
    ><ToneBarChart
        bars={bars}
        seriesName="Expected change"
        formatValue={formatPercent}
        formatAxisValue={formatOnePercentAxis}
        height={220}
        ariaLabel={tr("EndOfHorizonPanel.barChartOfTheExpected")}
      /></ChartPanel>
  );
}
