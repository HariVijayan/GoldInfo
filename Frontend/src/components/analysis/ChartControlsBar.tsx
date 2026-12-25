/**
 * Section 3: Chart timeframe controls.
 */
import { CHART_RANGE_OPTIONS } from "../../config/shared/chartRangeConfig";
import { PRICE_SERIES_OPTIONS } from "../../config/shared/priceSeriesConfig";
import type { ChartRangeKey } from "../../types/shared/chartTypes";
import type { PriceSeriesKey } from "../../types/shared/priceSeriesTypes";
import { tr, tv, useLanguage } from "../../i18n/translate";

type ChartControlsBarProps = {
  selectedSeriesKey: PriceSeriesKey;
  onSelectSeries: (seriesKey: PriceSeriesKey) => void;
  selectedRangeKey: ChartRangeKey;
  onSelectRange: (rangeKey: ChartRangeKey) => void;
  /** Ranges the downloaded data is long enough to fill. */
  coveredRangeKeys: ReadonlySet<ChartRangeKey>;
  coverageCaption: string;
};

/** The one place that sets what every chart on the dashboard shows. */
export function ChartControlsBar({
  selectedSeriesKey,
  onSelectSeries,
  selectedRangeKey,
  onSelectRange,
  coveredRangeKeys,
  coverageCaption,
}: ChartControlsBarProps) {
  useLanguage();
  return (
    <section className="panel chart-toolbar" aria-label={tr("ChartControlsBar.chartFilters")}><div className="chart-toolbar-group"><span className="chart-toolbar-label" id="chart-series-label">{tr("common.show")}</span><div role="radiogroup" aria-labelledby="chart-series-label" className="period-picker">{PRICE_SERIES_OPTIONS.map((seriesOption) => (
            <button
              key={seriesOption.key}
              type="button"
              role="radio"
              aria-checked={selectedSeriesKey === seriesOption.key}
              className="period-option"
              onClick={() => onSelectSeries(seriesOption.key)}
            >{tv(seriesOption.shortLabel)}</button>
          ))}</div></div><div className="chart-toolbar-group"><span className="chart-toolbar-label" id="chart-range-label">{tr("ChartControlsBar.timeRange")}</span><div
          role="radiogroup"
          aria-labelledby="chart-range-label"
          className="period-picker range-picker"
        >{CHART_RANGE_OPTIONS.map((rangeOption) => {
            const isCovered = coveredRangeKeys.has(rangeOption.key);
            return (
              <button
                key={rangeOption.key}
                type="button"
                role="radio"
                aria-checked={selectedRangeKey === rangeOption.key}
                aria-label={tr("ChartControlsBar.chartRange", [rangeOption.spokenLabel])}
                className="period-option period-option-compact"
                disabled={!isCovered}
                title={tv(isCovered
                    ? undefined
                    : tr("ChartControlsBar.notCoveredByThePeriod"))}
                onClick={() => onSelectRange(rangeOption.key)}
              >{tv(rangeOption.label)}</button>
            );
          })}</div></div><p className="chart-toolbar-caption" aria-live="polite">{tv(coverageCaption)}</p></section>
  );
}
