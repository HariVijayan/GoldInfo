/**
 * Section 8: "Year-by-year table".
 */
import { useState } from "react";

import { GOLD_LABEL } from "../../config/shared/displayLabels";
import type { CalendarYearRow } from "../../types/savings/savingsTypes";
import { formatSignedPercent } from "../../utils/savingsShared/savingsFormatters";
import { formatLongDate } from "../../utils/shared/chartDates";
import { CollapsiblePanel } from "../common/CollapsiblePanel";
import { tr, tv, trx, useLanguage } from "../../i18n/translate";

export function YearlyReturnsTable({ calendarYears }: { calendarYears: CalendarYearRow[] }) {
  useLanguage();
  const [isExpanded, setIsExpanded] = useState(false);
  const yearsGoldWon = calendarYears.filter((yearRow) => yearRow.gold_beat_savings).length;

  return (
    <CollapsiblePanel
      panelId="savings-yearly-table"
      title={tr("YearlyReturnsTable.yearByYearTable")}
      summary={tr("YearlyReturnsTable.goldAheadInOfYears", [yearsGoldWon, calendarYears.length])}
      isExpanded={isExpanded}
      onToggle={() => setIsExpanded((wasExpanded) => !wasExpanded)}
    ><div className="table-scroll table-scroll-tall"><table className="data-table"><thead><tr><th scope="col">{tr("common.year")}</th><th scope="col">{tr("YearlyReturnsTable.covers")}</th><th scope="col">{tv(GOLD_LABEL)}</th><th scope="col">{tr("common.inrSavings")}</th><th scope="col">{tr("common.ahead")}</th></tr></thead><tbody>{calendarYears.map((yearRow) => (
              <tr key={yearRow.year}><td>{tv(yearRow.year)}{tv(yearRow.is_partial_year ? "*" : "")}</td><td>{trx("common.to", [tv(formatLongDate(yearRow.period_start)), tv(formatLongDate(yearRow.period_end))])}</td><td>{tv(formatSignedPercent(yearRow.gold_change_pct))}</td><td>{tv(formatSignedPercent(yearRow.inr_savings_change_pct))}</td><td>{tv(yearRow.gold_beat_savings ? "Gold" : "Savings")}</td></tr>
            ))}</tbody></table></div><p className="chart-footnote">{tr("YearlyReturnsTable.theDataCoversOnlyPart")}</p></CollapsiblePanel>
  );
}
