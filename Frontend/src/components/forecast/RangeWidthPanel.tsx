/**
 * Section 4: "How the range widens".
 */
import type { PriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import type { SeriesPoint } from "../../types/shared/priceSeriesTypes";
import { formatShare } from "../../utils/shared/formatters";
import { AreaTrendChart } from "../common/AreaTrendChart";
import { ChartPanel } from "../common/ChartParts";
import { tr, useLanguage } from "../../i18n/translate";

type RangeWidthPanelProps = {
  seriesOption: PriceSeriesOption;
  rangeWidthSeries: SeriesPoint[];
  intervalPercent: number;
};

/** How much wider the uncertainty range gets the further ahead the forecast looks. */
export function RangeWidthPanel({ seriesOption, rangeWidthSeries, intervalPercent }: RangeWidthPanelProps) {
  useLanguage();
  return (
    <ChartPanel
      title={tr("RangeWidthPanel.howTheRangeWidens")}
      subtitle={tr("RangeWidthPanel.widthOfTheRangeAs", [seriesOption.shortLabel, intervalPercent])}
    ><AreaTrendChart
        points={rangeWidthSeries}
        seriesName="Range width"
        colorVariable="var(--color-gold)"
        baselineValue={0}
        formatValue={(value) => formatShare(value, 1)}
        formatAxisValue={(tickValue) => `${tickValue.toFixed(0)}%`}
        height={210}
        ariaLabel={tr("RangeWidthPanel.areaChartOfHowThe", [seriesOption.label])}
      /></ChartPanel>
  );
}
