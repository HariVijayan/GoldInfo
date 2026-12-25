/**
 * Section 1: Overall summary, "Gold or savings since <date>".
 */
import { GOLD_LABEL } from "../../config/shared/displayLabels";
import type { SavingsViewedResult } from "../../utils/savings/savingsPriceView";
import { describeInterest, formatGrams, formatPlainNumber, formatRate, formatSignedPercent, formatYears } from "../../utils/savingsShared/savingsFormatters";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatRupees, getChangeTone } from "../../utils/shared/formatters";
import { tv, trx, tr, useLanguage } from "../../i18n/translate";

type HoldingCardProps = {
  label: string;
  value: string;
  startLine: string;
  noteLine?: string;
  changePct: number | null;
  cagrPct: number | null;
};

function HoldingCard({ label, value, startLine, noteLine, changePct, cagrPct }: HoldingCardProps) {
  useLanguage();
  return (
    <article className="savings-card"><h3>{tv(label)}</h3><p className="savings-card-value">{tv(value)}</p><p className="savings-card-start">{tv(startLine)}</p>{noteLine && <p className="savings-card-start">{tv(noteLine)}</p>}<p className={`savings-card-change tone-${getChangeTone(changePct)}`}>{tv(formatSignedPercent(changePct))}<small>{trx("common.aYear", [tv(formatRate(cagrPct))])}</small></p></article>
  );
}

function describeVerdict(savingsResult: SavingsViewedResult): { text: string; tone: string } {
  const { comparison } = savingsResult.summary;
  const gapText = Math.abs(comparison.change_gap_points ?? 0).toLocaleString("en-IN", {
    maximumFractionDigits: 1,
  });

  if (comparison.leader === "tie") return { text: "Gold and savings finished level.", tone: "neutral" };
  return comparison.leader === "gold"
    ? { text: `Gold finished ahead by ${gapText} percentage points.`, tone: "positive" }
    : { text: `Savings finished ahead by ${gapText} percentage points.`, tone: "negative" };
}

export function SavingsHero({ savingsResult }: { savingsResult: SavingsViewedResult }) {
  useLanguage();
  const { summary, request } = savingsResult;
  const verdict = describeVerdict(savingsResult);
  const paidRetail = summary.gold.purchase_charge_pct > 0;

  return (
    <section className="panel savings-hero" aria-label={tr("common.result")}><h2>{trx("SavingsHero.goldOrSavingsSince", [tv(formatLongDate(request.effective_start_date))])}</h2><p className="hero-coverage">{trx("SavingsHero.to", [tv(formatYears(summary.holding_years)), tv(formatLongDate(request.end_date))])}</p><div className="savings-compare"><HoldingCard
          label={`${GOLD_LABEL}, ${formatGrams(summary.gold.grams)} g`}
          value={formatRupees(summary.gold.current_value_inr)}
          startLine={tr("SavingsHero.boughtFor", [formatRupees(summary.gold.invested_inr), paidRetail ? tr("common.retail2", [formatPlainNumber(summary.gold.purchase_charge_pct)]) : ""])}
          noteLine={
            paidRetail ? tr("SavingsHero.valuedAtTheOriginalPrice", [formatRupees(summary.gold.end_price_per_gram)]) : undefined
          }
          changePct={summary.gold.change_pct}
          cagrPct={summary.gold.cagr_pct}
        /><HoldingCard
          label={tr("SavingsHero.inrSavings", [describeInterest(request.annual_interest_rate_pct, request.compounding)])}
          value={formatRupees(summary.inr_savings.final_value_inr)}
          startLine={tr("SavingsHero.startedWith", [formatRupees(summary.inr_savings.principal_inr)])}
          changePct={summary.inr_savings.change_pct}
          cagrPct={summary.inr_savings.cagr_pct}
        /></div><p className={`savings-verdict tone-${verdict.tone}`}>{tv(verdict.text)}</p></section>
  );
}
