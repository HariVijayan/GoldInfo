/**
 * Section 5: The key numbers (statistics grid).
 */
import type { MonthlyViewedResult } from "../../utils/savingsMonthly/monthlyPriceView";
import { formatSignedRupees } from "../../utils/savingsMonthly/savingsMonthlyFormatters";
import { formatMultiple, formatRate, formatSignedPercent, formatYears } from "../../utils/savingsShared/savingsFormatters";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatRupees, formatShare, getChangeTone } from "../../utils/shared/formatters";
import { MetricCard } from "../common/DashboardLayout";
import { tr, useLanguage } from "../../i18n/translate";

export function MonthlyStatsGrid({ monthlyResult }: { monthlyResult: MonthlyViewedResult }) {
  useLanguage();
  const { summary, request } = monthlyResult;
  const { gold, inr_rd: rd, comparison } = summary;
  const usesCheapestDay = request.buy_rule === "lowest_in_window";

  return (
    <section className="metrics-grid" aria-label={tr("common.keyStatistics")}><MetricCard
        metricTitle="Money paid in"
        metricValue={formatRupees(summary.total_invested_inr)}
        metricCaption={`${summary.installment_count} × ${formatRupees(request.monthly_investment_inr)}`}
      /><MetricCard
        metricTitle="Holding period"
        metricValue={formatYears(summary.holding_years)}
        metricCaption={tr("MonthlyStatsGrid.firstPaymentToLastDate")}
      /><MetricCard
        metricTitle="Rate the RD needed"
        metricValue={formatRate(comparison.break_even_rd_rate_pct)}
        metricCaption={tr("common.aYearToMatchGold")}
      /><MetricCard
        metricTitle="Gold's growth vs RD"
        metricValue={formatMultiple(comparison.gold_to_rd_value_ratio)}
        metricCaption={tr("MonthlyStatsGrid.finalGoldValueFinalRd")}
      /><MetricCard
        metricTitle="Months gold beat the RD"
        metricValue={formatShare(comparison.share_of_installments_gold_ahead_pct, 0)}
        metricCaption={tr("MonthlyStatsGrid.eachInstallmentVsItsRd")}
      /><MetricCard
        metricTitle="Days gold was ahead"
        metricValue={formatShare(comparison.share_of_days_gold_ahead_pct, 0)}
        metricCaption={tr("MonthlyStatsGrid.portfolioVsRdBalance")}
      /><MetricCard
        metricTitle="Cheapest purchase"
        metricValue={`${formatRupees(gold.cheapest_purchase.price_per_gram)} /g`}
        metricCaption={formatLongDate(gold.cheapest_purchase.date)}
      /><MetricCard
        metricTitle="Priciest purchase"
        metricValue={`${formatRupees(gold.priciest_purchase.price_per_gram)} /g`}
        metricCaption={formatLongDate(gold.priciest_purchase.date)}
      /><MetricCard
        metricTitle="Gold's biggest lead"
        metricValue={formatSignedRupees(comparison.max_gold_lead.value)}
        metricCaption={formatLongDate(comparison.max_gold_lead.date)}
        changeTone={getChangeTone(comparison.max_gold_lead.value)}
      /><MetricCard
        metricTitle="Gold's biggest shortfall"
        metricValue={formatSignedRupees(comparison.max_gold_shortfall.value)}
        metricCaption={formatLongDate(comparison.max_gold_shortfall.date)}
        changeTone={getChangeTone(comparison.max_gold_shortfall.value)}
      /><MetricCard
        metricTitle="Cheapest-day edge"
        metricValue={usesCheapestDay ? formatSignedPercent(gold.timing_edge_pct) : tr("MonthlyStatsGrid.notUsed")}
        metricCaption={
          usesCheapestDay ? tr("MonthlyStatsGrid.moreGoldThanBuyingOn") : tr("MonthlyStatsGrid.goldBoughtOnTheFirst")
        }
      /><MetricCard
        metricTitle="RD interest earned"
        metricValue={formatRupees(rd.interest_earned_inr)}
        metricCaption={tr("MonthlyStatsGrid.aYearOnTheMoney", [formatRate(rd.xirr_pct)])}
        changeTone="positive"
      /></section>
  );
}
