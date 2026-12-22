/**
 * Section 1: The three series at a glance (one card each).
 */
import { PRICE_SERIES_OPTIONS, type PriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import type { EndOfHorizonSummary, ForecastSeriesKey } from "../../types/forecast/forecastTypes";
import { formatPercent, formatSeriesValue, getChangeTone } from "../../utils/shared/formatters";

type ForecastSeriesCardsProps = {
  endOfHorizon: Record<ForecastSeriesKey, EndOfHorizonSummary>;
  selectedSeriesKey: ForecastSeriesKey;
  onSelectSeries: (seriesKey: ForecastSeriesKey) => void;
};

/** One card per price. Choosing a card picks which price the charts show. */
export function ForecastSeriesCards({ endOfHorizon, selectedSeriesKey, onSelectSeries }: ForecastSeriesCardsProps) {
  return (
    <section className="forecast-cards span-both" role="radiogroup" aria-label="Choose a price to chart">
      {PRICE_SERIES_OPTIONS.map((option) => (
        <ForecastSummaryCard
          key={option.key}
          seriesOption={option}
          summary={endOfHorizon[option.key]}
          isSelected={selectedSeriesKey === option.key}
          onSelect={() => onSelectSeries(option.key)}
        />
      ))}
    </section>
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
  return (
    <button
      type="button"
      role="radio"
      aria-checked={isSelected}
      className="forecast-card"
      onClick={onSelect}
    >
      <span className="forecast-card-label">{seriesOption.label}</span>
      <span className="forecast-card-price">
        {formatSeriesValue(seriesOption, summary.forecast)}{" "}
        <small>{seriesOption.unitDescription}</small>
      </span>
      <span className={`forecast-card-change tone-${getChangeTone(summary.change_pct)}`}>
        {formatPercent(summary.change_pct)} from {formatSeriesValue(seriesOption, summary.latest)}
      </span>
      <span className="forecast-card-range">
        Range {formatSeriesValue(seriesOption, summary.lower)} to{" "}
        {formatSeriesValue(seriesOption, summary.upper)}
      </span>
    </button>
  );
}
