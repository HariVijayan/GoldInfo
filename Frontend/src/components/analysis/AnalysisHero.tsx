/**
 * Section 1: Overall summary (latest price, changes and the range gauge).
 */
import { GOLD_LABEL, INR_LABEL } from "../../config/shared/displayLabels";
import { getPriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import type { AnalysisMetrics } from "../../types/analysis/analysisTypes";
import { clampPercent, formatDate, formatRupees, formatShare } from "../../utils/shared/formatters";

type AnalysisHeroProps = {
  metrics: AnalysisMetrics;
  selectedPeriodLabel: string;
};

export function AnalysisHero({ metrics, selectedPeriodLabel }: AnalysisHeroProps) {
  const unitDescription = getPriceSeriesOption("gold_inr_per_gram").unitDescription;

  return (
    <section className="panel hero-panel" aria-label="Latest price">
      <p className="hero-label">
        Latest {GOLD_LABEL} price in {INR_LABEL}, {formatDate(metrics.latest_observation_date)}
      </p>
      <p className="hero-price">
        {formatRupees(metrics.latest_price)} <span className="hero-unit">{unitDescription}</span>
      </p>
      <p className="hero-coverage">
        {selectedPeriodLabel} selected. Data covers {formatDate(metrics.period_start)} to{" "}
        {formatDate(metrics.period_end)} across {metrics.observation_count.toLocaleString("en-IN")}{" "}
        observations.
      </p>

      <RangeGauge
        formatValue={formatRupees}
        historicalLow={metrics.historical_low}
        historicalLowDate={metrics.historical_low_date}
        historicalHigh={metrics.historical_high}
        historicalHighDate={metrics.historical_high_date}
        rangePositionPercent={metrics.range_position_pct}
      />
    </section>
  );
}

type RangeGaugeProps = {
  formatValue: (value: number) => string;
  historicalLow: number;
  historicalLowDate: string;
  historicalHigh: number;
  historicalHighDate: string;
  rangePositionPercent: number | null;
};

function RangeGauge({
  formatValue,
  historicalLow,
  historicalLowDate,
  historicalHigh,
  historicalHighDate,
  rangePositionPercent,
}: RangeGaugeProps) {
  const markerPercent = clampPercent(rangePositionPercent);

  return (
    <div className="range-gauge">
      <p className="range-gauge-summary">
        Trading at <strong>{formatShare(rangePositionPercent, 2)}</strong> of the way up its range
        for this period.
      </p>

      <div
        className="range-track"
        role="meter"
        aria-label="Position within historical range"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(markerPercent)}
      >
        <div className="range-fill" style={{ width: `${markerPercent}%` }} />
        <div className="range-marker" style={{ left: `${markerPercent}%` }} />
      </div>

      <div className="range-ends">
        <div>
          <span className="range-end-label">Low</span>
          <span className="range-end-price">{formatValue(historicalLow)}</span>
          <small>{formatDate(historicalLowDate)}</small>
        </div>
        <div className="range-end-right">
          <span className="range-end-label">High</span>
          <span className="range-end-price">{formatValue(historicalHigh)}</span>
          <small>{formatDate(historicalHighDate)}</small>
        </div>
      </div>
    </div>
  );
}
