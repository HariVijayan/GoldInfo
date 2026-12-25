import { TrendingDown, TrendingUp } from "lucide-react";
import { useState } from "react";
import { TREND_SORT_OPTIONS, type TrendSortKey } from "../../config/trend/trendConfig";
import type { TrendPeriod, TrendResult } from "../../types/trend/trendTypes";
import { ChoiceGroup } from "../common/FormControls";
import { TrendPeriodCard } from "./TrendPeriodCard";
import { tr, tv, useLanguage } from "../../i18n/translate";

type Direction = TrendPeriod["direction"];

const COMPARATORS: Record<TrendSortKey, (first: TrendPeriod, second: TrendPeriod) => number> = {
  newest: (first, second) => second.inference_date.localeCompare(first.inference_date),
  oldest: (first, second) => first.inference_date.localeCompare(second.inference_date),
  highest: (first, second) => Math.abs(second.move_pct) - Math.abs(first.move_pct),
  lowest: (first, second) => Math.abs(first.move_pct) - Math.abs(second.move_pct),
};

/** The Spikes and Falls tabs, with one sort order for both. */
export function TrendResults({ result, priceMultiplier }: { result: TrendResult; priceMultiplier: number }) {
  useLanguage();
  const [activeDirection, setActiveDirection] = useState<Direction>("spike");
  const [sortKey, setSortKey] = useState<TrendSortKey>("newest");

  const tabs = [
    {
      direction: "spike" as const,
      label: "Spikes",
      periods: result.spikes,
      found: result.spikes_found,
      thresholdPct: result.request.spike_threshold_pct,
    },
    {
      direction: "fall" as const,
      label: "Falls",
      periods: result.falls,
      found: result.falls_found,
      thresholdPct: result.request.fall_threshold_pct,
    },
  ];

  return (
    <><div className="tab-list" role="tablist" aria-label={tr("TrendResults.trendDirection")}>{tabs.map((tab) => (
          <button
            key={tab.direction}
            type="button"
            role="tab"
            id={`trend-tab-${tab.direction}`}
            aria-selected={activeDirection === tab.direction}
            aria-controls={`trend-list-${tab.direction}`}
            className="tab-button"
            onClick={() => setActiveDirection(tab.direction)}
          >{tab.direction === "spike" ? <TrendingUp aria-hidden="true" /> : <TrendingDown aria-hidden="true" />}{tv(tab.label)}{" "}({tv(tab.periods.length)})
          </button>
        ))}</div><ChoiceGroup label={tr("TrendResults.sortBy")} options={TREND_SORT_OPTIONS} value={sortKey} onChange={setSortKey} />{/* Both lists stay mounted, so opened cards stay open when switching tabs or sorting. */}{tabs.map((tab) => {
        // The most recent trend starts open, whatever the sort order.
        const latestDate = [...tab.periods].sort(COMPARATORS.newest)[0]?.inference_date;
        return (
          <div
            key={tab.direction}
            className="view trend-list"
            role="tabpanel"
            id={`trend-list-${tab.direction}`}
            aria-labelledby={`trend-tab-${tab.direction}`}
            hidden={activeDirection !== tab.direction}
          ><p className="trend-summary" role="status">{tv(tab.periods.length === 0
                ? `No completed ${tab.direction} of ${tab.thresholdPct}% or more in these dates. Try a smaller percentage or a longer range.`
                : `Showing ${tab.periods.length} of ${tab.found} ${tab.direction}s of ${tab.thresholdPct}% or more.`)}</p>{[...tab.periods].sort(COMPARATORS[sortKey]).map((period) => (
              <TrendPeriodCard
                key={`${result.run_id}-${period.inference_date}`}
                period={period}
                priceMultiplier={priceMultiplier}
                isExpandedAtFirst={period.inference_date === latestDate}
                minimumConfidencePct={result.request.relevance_threshold_pct}
              />
            ))}</div>
        );
      })}</>
  );
}
