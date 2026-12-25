/**
 * Section 7: "Why gold rose in rupees".
 */
import { GOLD_LABEL, RUPEE_SYMBOL } from "../../config/shared/displayLabels";
import type { CurrencyEffect } from "../../types/savings/savingsTypes";
import { formatSignedPercent } from "../../utils/savingsShared/savingsFormatters";
import { formatPrice, getChangeTone } from "../../utils/shared/formatters";
import { ChartPanel } from "../common/ChartParts";
import { MetricCard } from "../common/DashboardLayout";
import { tr, useLanguage } from "../../i18n/translate";

export function CurrencyEffectPanel({ currencyEffect }: { currencyEffect: CurrencyEffect }) {
  useLanguage();
  const rupeeWeakened = (currencyEffect.usd_inr_change_pct ?? 0) >= 0;
  const hasRetailCost = (currencyEffect.retail_cost_effect_pct ?? 0) !== 0;

  return (
    <ChartPanel
      span="single"
      title={tr("CurrencyEffectPanel.whyGoldRoseInRupees")}
      subtitle={tr("CurrencyEffectPanel.goldIsPricedInDollars")}
    ><div className="metrics-grid metrics-grid-compact"><MetricCard
          metricTitle={tr("CurrencyEffectPanel.inUsd", [GOLD_LABEL])}
          metricValue={formatSignedPercent(currencyEffect.gold_usd_change_pct)}
          metricCaption={tr("CurrencyEffectPanel.toPerOz", [formatPrice(currencyEffect.start_gold_usd_per_ounce), formatPrice(
            currencyEffect.end_gold_usd_per_ounce
          )])}
          changeTone={getChangeTone(currencyEffect.gold_usd_change_pct)}
        /><MetricCard
          metricTitle={tr("CurrencyEffectPanel.rupeeAgainstTheDollar")}
          metricValue={formatSignedPercent(currencyEffect.usd_inr_change_pct)}
          metricCaption={tr("CurrencyEffectPanel.toPerRupee", [RUPEE_SYMBOL, formatPrice(currencyEffect.start_inr_per_usd), RUPEE_SYMBOL, formatPrice(
            currencyEffect.end_inr_per_usd
          ), rupeeWeakened ? "weaker" : "stronger"])}
        />{hasRetailCost && (
          <MetricCard
            metricTitle="Retail charge paid"
            metricValue={formatSignedPercent(currencyEffect.retail_cost_effect_pct)}
            metricCaption={tr("CurrencyEffectPanel.boughtAboveValuedAtThe")}
            changeTone="negative"
          />
        )}<MetricCard
          metricTitle={tr("CurrencyEffectPanel.in", [GOLD_LABEL, RUPEE_SYMBOL])}
          metricValue={formatSignedPercent(currencyEffect.gold_inr_change_pct)}
          metricCaption={hasRetailCost ? tr("CurrencyEffectPanel.allOfTheAboveCombined") : tr("CurrencyEffectPanel.theTwoCombined")}
          changeTone={getChangeTone(currencyEffect.gold_inr_change_pct)}
        /></div></ChartPanel>
  );
}
