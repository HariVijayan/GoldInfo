/**
 * Section 5: "Where each price could land".
 */
import type { ComponentProps } from "react";

import { getPriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import type { ForecastRangeBarModel } from "../../utils/forecast/forecastDashboardModel";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatPercent, formatSeriesValue, getChangeTone } from "../../utils/shared/formatters";
import { ChartPanel } from "../common/ChartParts";
import { tr, tv, trx, useLanguage } from "../../i18n/translate";

type RangeLandingPanelProps = {
  rangeBarModels: ComponentProps<typeof ForecastRangeBars>["rangeBarModels"];
  intervalPercent: number;
  endDate: string;
};

/** The low-to-high range each price could end at, as a change from today. */
export function RangeLandingPanel({ rangeBarModels, intervalPercent, endDate }: RangeLandingPanelProps) {
  useLanguage();
  return (
    <ChartPanel
      title={tr("RangeLandingPanel.whereEachPriceCouldLand")}
      subtitle={tr("RangeLandingPanel.byAsAChangeFrom", [formatLongDate(endDate)])}
    ><ForecastRangeBars rangeBarModels={rangeBarModels} intervalPercent={intervalPercent} /></ChartPanel>
  );
}

type ForecastRangeBarsProps = {
  rangeBarModels: ForecastRangeBarModel[];
  intervalPercent: number;
};

/**
 * One bar per series on its own percentage scale: the tick is the latest
 * actual value, the band is the likely range, the dot is the forecast.
 */
function ForecastRangeBars({ rangeBarModels, intervalPercent }: ForecastRangeBarsProps) {
  useLanguage();
  return (
    <><ul className="range-bar-list">{rangeBarModels.map((rangeBarModel) => {
          const seriesOption = getPriceSeriesOption(rangeBarModel.seriesKey);

          const scaleMinimum = Math.min(rangeBarModel.lowerChangePct, 0);
          const scaleMaximum = Math.max(rangeBarModel.upperChangePct, 0);
          const padding = (scaleMaximum - scaleMinimum) * 0.12 || 1;
          const paddedMinimum = scaleMinimum - padding;
          const paddedSpan = scaleMaximum + padding - paddedMinimum;
          const positionOf = (changePct: number) => ((changePct - paddedMinimum) / paddedSpan) * 100;

          const bandStart = positionOf(rangeBarModel.lowerChangePct);
          const bandWidth = positionOf(rangeBarModel.upperChangePct) - bandStart;

          return (
            <li key={rangeBarModel.seriesKey} className="range-bar-item"><div className="range-bar-heading"><span>{tv(seriesOption.shortLabel)}</span><strong className={`tone-${getChangeTone(rangeBarModel.forecastChangePct)}`}>{tv(formatPercent(rangeBarModel.forecastChangePct))}</strong></div><div
                className="range-bar-track"
                role="img"
                aria-label={tr("RangeLandingPanel.forecastLikelyBetweenAnd", [seriesOption.label, formatSeriesValue(
                  seriesOption,
                  rangeBarModel.forecast
                ), formatSeriesValue(seriesOption, rangeBarModel.lower), formatSeriesValue(
                  seriesOption,
                  rangeBarModel.upper
                )])}
              ><div className="range-bar-band" style={{ left: `${bandStart}%`, width: `${bandWidth}%` }} /><div className="range-bar-latest" style={{ left: `${positionOf(0)}%` }} /><div className="range-bar-forecast" style={{ left: `${positionOf(rangeBarModel.forecastChangePct)}%` }} /></div><div className="range-bar-values"><span>{tv(formatSeriesValue(seriesOption, rangeBarModel.lower))}{" "}<small>({tv(formatPercent(rangeBarModel.lowerChangePct))})</small></span><span>{tv(formatSeriesValue(seriesOption, rangeBarModel.upper))}{" "}<small>({tv(formatPercent(rangeBarModel.upperChangePct))})</small></span></div></li>
          );
        })}</ul><p className="chart-footnote">{trx("RangeLandingPanel.theTickIsTodayS", [tv(intervalPercent)])}</p></>
  );
}
