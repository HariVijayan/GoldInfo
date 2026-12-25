/**
 * Section 1: Overall summary (monthly gold against the recurring deposit).
 */
import { GOLD_LABEL } from "../../config/shared/displayLabels";
import type { MonthlyViewedResult } from "../../utils/savingsMonthly/monthlyPriceView";
import { formatMonthLabel } from "../../utils/savingsMonthly/savingsMonthlyFormatters";
import { describeInterest, formatGrams, formatPlainNumber, formatRate, formatSignedPercent, formatYears } from "../../utils/savingsShared/savingsFormatters";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatRupees, getChangeTone } from "../../utils/shared/formatters";
import { tv, trx, tr, useLanguage } from "../../i18n/translate";

type CardProps = {
  label: string;
  value: string;
  startLine: string;
  noteLine?: string;
  changePct: number | null;
  xirrPct: number | null;
};

function HoldingCard({ label, value, startLine, noteLine, changePct, xirrPct }: CardProps) {
  useLanguage();
  return (
    <article className="savings-card"><h3>{tv(label)}</h3><p className="savings-card-value">{tv(value)}</p><p className="savings-card-start">{tv(startLine)}</p>{noteLine && <p className="savings-card-start">{tv(noteLine)}</p>}<p className={`savings-card-change tone-${getChangeTone(changePct)}`}>{tv(formatSignedPercent(changePct))}<small>{trx("common.aYear", [tv(formatRate(xirrPct))])}</small></p></article>
  );
}

export function MonthlyHero({ monthlyResult }: { monthlyResult: MonthlyViewedResult }) {
  useLanguage();
  const { summary, request } = monthlyResult;
  const { gold, inr_rd: rd, comparison } = summary;
  const paidRetail = gold.purchase_charge_pct > 0;
  const gapText = formatRupees(Math.abs(comparison.final_value_gap_inr));

  const verdict =
    comparison.leader === "tie"
      ? { text: "Gold and the RD finished level.", tone: "neutral" }
      : comparison.leader === "gold"
        ? { text: `Gold finished ahead by ${gapText}.`, tone: "positive" }
        : { text: `The RD finished ahead by ${gapText}.`, tone: "negative" };

  return (
    <section className="panel savings-hero" aria-label={tr("common.result")}><h2>{trx("MonthlyHero.aMonthSince", [tv(formatRupees(request.monthly_investment_inr)), tv(formatMonthLabel(summary.first_deposit_date.slice(0, 7)))])}</h2><p className="hero-coverage">{trx("MonthlyHero.installmentsOverValuedOnTotal", [tv(summary.installment_count), tv(formatYears(summary.holding_years)), tv(formatLongDate(request.end_date)), tv(formatRupees(summary.total_invested_inr))])}</p><div className="savings-compare"><HoldingCard
          label={`${GOLD_LABEL}, ${formatGrams(gold.total_grams)} g`}
          value={formatRupees(gold.current_value_inr)}
          startLine={tr("MonthlyHero.averageCostAGram", [formatRupees(gold.average_cost_per_gram)])}
          noteLine={
            paidRetail
              ? tr("MonthlyHero.boughtAtRetailValuedAt", [formatPlainNumber(gold.purchase_charge_pct)])
              : undefined
          }
          changePct={gold.return_pct}
          xirrPct={gold.xirr_pct}
        /><HoldingCard
          label={tr("MonthlyHero.rd", [describeInterest(request.annual_interest_rate_pct, request.compounding)])}
          value={formatRupees(rd.maturity_value_inr)}
          startLine={tr("MonthlyHero.interestEarned", [formatRupees(rd.interest_earned_inr)])}
          changePct={rd.return_pct}
          xirrPct={rd.xirr_pct}
        /></div><p className={`savings-verdict tone-${verdict.tone}`}>{tv(verdict.text)}</p></section>
  );
}
