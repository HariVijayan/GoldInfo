/**
 * Section 6: The key numbers (statistics grid).
 */
import type { SavingsViewedResult } from "../../utils/savings/savingsPriceView";
import { formatGrams, formatMultiple, formatRate, formatSignedPercent, formatYears } from "../../utils/savingsShared/savingsFormatters";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatRupees, formatShare, getChangeTone } from "../../utils/shared/formatters";
import { MetricCard } from "../common/DashboardLayout";
import { tr, useLanguage } from "../../i18n/translate";

export function SavingsStatsGrid({ savingsResult }: { savingsResult: SavingsViewedResult }) {
  useLanguage();
  const { summary } = savingsResult;
  const { gold, inr_savings: savings, comparison } = summary;

  return (
    <section className="metrics-grid" aria-label={tr("common.keyStatistics")}><MetricCard
        metricTitle="Holding period"
        metricValue={formatYears(summary.holding_years)}
        metricCaption={tr("common.days", [summary.holding_days.toLocaleString("en-IN")])}
      /><MetricCard
        metricTitle="Rate savings needed"
        metricValue={formatRate(comparison.break_even_annual_rate_pct)}
        metricCaption={tr("common.aYearToMatchGold")}
      /><MetricCard
        metricTitle="Days gold was ahead"
        metricValue={formatShare(comparison.share_of_days_gold_ahead_pct, 0)}
        metricCaption={tr("SavingsStatsGrid.byGrowthSinceTheStart")}
      /><MetricCard
        metricTitle="Savings in gold terms"
        metricValue={`${formatGrams(comparison.gold_equivalent_grams_now)} g`}
        metricCaption={tr("SavingsStatsGrid.gAtTheStart", [formatGrams(comparison.gold_equivalent_grams_at_start)])}
        changeTone={getChangeTone(comparison.gold_purchasing_power_change_pct)}
      /><MetricCard
        metricTitle="Gold's worst fall"
        metricValue={formatSignedPercent(gold.max_drawdown_pct)}
        metricCaption={tr("common.to", [formatLongDate(gold.peak_date), formatLongDate(gold.trough_date)])}
        changeTone="negative"
      /><MetricCard
        metricTitle="Gold volatility"
        metricValue={formatShare(gold.annualized_volatility_pct)}
        metricCaption={tr("SavingsStatsGrid.aYearFromDailyMoves")}
      /><MetricCard
        metricTitle="Gold's highest value"
        metricValue={formatRupees(gold.highest_value.value)}
        metricCaption={formatLongDate(gold.highest_value.date)}
      /><MetricCard
        metricTitle="Gold's lowest value"
        metricValue={formatRupees(gold.lowest_value.value)}
        metricCaption={formatLongDate(gold.lowest_value.date)}
      /><MetricCard
        metricTitle="Interest earned"
        metricValue={formatRupees(savings.interest_earned_inr)}
        metricCaption={
          savings.effective_annual_yield_pct === null
            ? tr("SavingsStatsGrid.simpleInterest")
            : tr("SavingsStatsGrid.effectiveYearlyYield", [formatRate(savings.effective_annual_yield_pct)])
        }
        changeTone="positive"
      /><MetricCard
        metricTitle="Gold's growth vs savings"
        metricValue={formatMultiple(comparison.gold_to_savings_growth_ratio)}
        metricCaption={tr("SavingsStatsGrid.goldSMultipleDividedBy")}
      /></section>
  );
}
