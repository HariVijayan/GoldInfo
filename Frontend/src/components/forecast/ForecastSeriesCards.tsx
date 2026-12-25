/**
 * Section 1: The three series at a glance (one card each).
 */
import { PRICE_SERIES_OPTIONS, type PriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import type { EndOfHorizonSummary, ForecastSeriesKey } from "../../types/forecast/forecastTypes";
import { formatPercent, formatSeriesValue, getChangeTone } from "../../utils/shared/formatters";
import { tr, tv, trx, useLanguage } from "../../i18n/translate";

type ForecastSeriesCardsProps = {
  endOfHorizon: Record<ForecastSeriesKey, EndOfHorizonSummary>;
  selectedSeriesKey: ForecastSeriesKey;
  onSelectSeries: (seriesKey: ForecastSeriesKey) => void;
};

/** One card per price. Choosing a card picks which price the charts show. */
export function ForecastSeriesCards({ endOfHorizon, selectedSeriesKey, onSelectSeries }: ForecastSeriesCardsProps) {
  useLanguage();
  return (
    <section className="forecast-cards span-both" role="radiogroup" aria-label={tr("ForecastSeriesCards.chooseAPriceToChart")}>{PRICE_SERIES_OPTIONS.map((option) => (
        <ForecastSummaryCard
          key={option.key}
          seriesOption={option}
          summary={endOfHorizon[option.key]}
          isSelected={selectedSeriesKey === option.key}
          onSelect={() => onSelectSeries(option.key)}
        />
      ))}</section>
  );
}

type ForecastSummaryCardProps = {
  seriesOption: PriceSeriesOption;
  summary: EndOfHorizonSummary;
  isSelected: boolean;
  onSelect: () => void;
};

function ForecastSummaryCard({
  seriesOption,
  summary,
  isSelected,
  onSelect,
}: ForecastSummaryCardProps) {
  useLanguage();
  return (
    <button
      type="button"
      role="radio"
      aria-checked={isSelected}
      className="forecast-card"
      onClick={onSelect}
    ><span className="forecast-card-label">{tv(seriesOption.label)}</span><span className="forecast-card-price">{tv(formatSeriesValue(seriesOption, summary.forecast))}{" "}<small>{tv(seriesOption.unitDescription)}</small></span><span className={`forecast-card-change tone-${getChangeTone(summary.change_pct)}`}>{trx("ForecastSeriesCards.from", [tv(formatPercent(summary.change_pct)), tv(formatSeriesValue(seriesOption, summary.latest))])}</span><span className="forecast-card-range">{trx("ForecastSeriesCards.rangeTo", [tv(formatSeriesValue(seriesOption, summary.lower)), tv(formatSeriesValue(seriesOption, summary.upper))])}</span></button>
  );
}
