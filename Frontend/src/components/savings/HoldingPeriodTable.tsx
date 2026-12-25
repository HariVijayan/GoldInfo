/**
 * Section 9: "Does the start date matter?".
 */
import type { HoldingPeriodOutcome } from "../../types/savings/savingsTypes";
import { formatRate } from "../../utils/savingsShared/savingsFormatters";
import { formatShare } from "../../utils/shared/formatters";
import { ChartEmptyMessage, ChartPanel } from "../common/ChartParts";
import { tr, tv, useLanguage } from "../../i18n/translate";

export function HoldingPeriodTable({ outcomes }: { outcomes: HoldingPeriodOutcome[] }) {
  useLanguage();
  return (
    <ChartPanel
      title={tr("HoldingPeriodTable.doesTheStartDateMatter")}
      subtitle={tr("HoldingPeriodTable.everyDayInTheChosen")}
    >{outcomes.length === 0 ? (
        <ChartEmptyMessage message={tr("HoldingPeriodTable.theChosenRangeIsShorter")} />
      ) : (
        <div className="table-scroll"><table className="data-table"><thead><tr><th scope="col">{tr("HoldingPeriodTable.heldFor")}</th><th scope="col">{tr("HoldingPeriodTable.startDates")}</th><th scope="col">{tr("HoldingPeriodTable.goldGained")}</th><th scope="col">{tr("HoldingPeriodTable.goldBeatSavings")}</th><th scope="col">{tr("HoldingPeriodTable.medianGoldAYear")}</th><th scope="col">{tr("HoldingPeriodTable.worst")}</th><th scope="col">{tr("common.best")}</th></tr></thead><tbody>{outcomes.map((outcome) => (
                <tr key={outcome.years}><td>{tv(outcome.years)}{tv(outcome.years === 1 ? "year" : "years")}</td><td>{tv(outcome.window_count.toLocaleString("en-IN"))}</td><td>{tv(formatShare(outcome.gold_gain_share_pct, 0))}</td><td>{tv(formatShare(outcome.gold_beat_savings_share_pct, 0))}</td><td>{tv(formatRate(outcome.median_gold_cagr_pct))}</td><td>{tv(formatRate(outcome.worst_gold_cagr_pct))}</td><td>{tv(formatRate(outcome.best_gold_cagr_pct))}</td></tr>
              ))}</tbody></table></div>
      )}<p className="chart-footnote">{tr("HoldingPeriodTable.windowsOverlapSoTheseShares")}</p></ChartPanel>
  );
}
