/**
 * Section 1: Overall summary (latest price, changes and the range gauge).
 */
import { GOLD_LABEL, INR_LABEL } from "../../config/shared/displayLabels";
import { getPriceSeriesOption } from "../../config/shared/priceSeriesConfig";
import type { AnalysisMetrics } from "../../types/analysis/analysisTypes";
import { clampPercent, formatDate, formatRupees, formatShare } from "../../utils/shared/formatters";
import { tr, tv, trx, useLanguage } from "../../i18n/translate";

type AnalysisHeroProps = {
  metrics: AnalysisMetrics;
  selectedPeriodLabel: string;
};

export function AnalysisHero({ metrics, selectedPeriodLabel }: AnalysisHeroProps) {
  useLanguage();
  const unitDescription = getPriceSeriesOption("gold_inr_per_gram").unitDescription;

  return (
    <section className="panel hero-panel" aria-label={tr("AnalysisHero.latestPrice")}><p className="hero-label">{trx("AnalysisHero.latestPriceIn", [tv(GOLD_LABEL), tv(INR_LABEL), tv(formatDate(metrics.latest_observation_date))])}</p><p className="hero-price">{tv(formatRupees(metrics.latest_price))}<span className="hero-unit">{tv(unitDescription)}</span></p><p className="hero-coverage">{trx("AnalysisHero.selectedDataCoversToAcross", [tv(selectedPeriodLabel), tv(formatDate(metrics.period_start)), tv(formatDate(metrics.period_end)), tv(metrics.observation_count.toLocaleString("en-IN"))])}</p><RangeGauge
        formatValue={formatRupees}
        historicalLow={metrics.historical_low}
        historicalLowDate={metrics.historical_low_date}
        historicalHigh={metrics.historical_high}
        historicalHighDate={metrics.historical_high_date}
        rangePositionPercent={metrics.range_position_pct}
      /></section>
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
  useLanguage();
  const markerPercent = clampPercent(rangePositionPercent);

  return (
    <div className="range-gauge"><p className="range-gauge-summary">{trx("AnalysisHero.tradingAtOfTheWay", [<strong>{tv(formatShare(rangePositionPercent, 2))}</strong>])}</p><div
        className="range-track"
        role="meter"
        aria-label={tr("AnalysisHero.positionWithinHistoricalRange")}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(markerPercent)}
      ><div className="range-fill" style={{ width: `${markerPercent}%` }} /><div className="range-marker" style={{ left: `${markerPercent}%` }} /></div><div className="range-ends"><div><span className="range-end-label">{tr("AnalysisHero.low")}</span><span className="range-end-price">{tv(formatValue(historicalLow))}</span><small>{tv(formatDate(historicalLowDate))}</small></div><div className="range-end-right"><span className="range-end-label">{tr("AnalysisHero.high")}</span><span className="range-end-price">{tv(formatValue(historicalHigh))}</span><small>{tv(formatDate(historicalHighDate))}</small></div></div></div>
  );
}
