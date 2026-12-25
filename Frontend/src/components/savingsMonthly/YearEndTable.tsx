/**
 * Section 6: "Year-end snapshots".
 */
import { useState } from "react";

import { GOLD_LABEL } from "../../config/shared/displayLabels";
import type { MonthlyYearEndRow } from "../../types/savingsMonthly/savingsMonthlyTypes";
import { formatSignedRupees } from "../../utils/savingsMonthly/savingsMonthlyFormatters";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatRupees } from "../../utils/shared/formatters";
import { CollapsiblePanel } from "../common/CollapsiblePanel";
import { tr, tv, useLanguage } from "../../i18n/translate";

export function YearEndTable({ yearEndRows }: { yearEndRows: MonthlyYearEndRow[] }) {
  useLanguage();
  const [isExpanded, setIsExpanded] = useState(false);
  const yearsGoldAhead = yearEndRows.filter((yearRow) => yearRow.gold_ahead).length;

  return (
    <CollapsiblePanel
      panelId="monthly-year-end-table"
      title={tr("YearEndTable.yearEndSnapshots")}
      summary={tr("YearEndTable.goldAheadAtOfYear", [yearsGoldAhead, yearEndRows.length])}
      isExpanded={isExpanded}
      onToggle={() => setIsExpanded((wasExpanded) => !wasExpanded)}
    ><div className="table-scroll table-scroll-tall"><table className="data-table"><thead><tr><th scope="col">{tr("common.year")}</th><th scope="col">{tr("YearEndTable.asOf")}</th><th scope="col">{tr("common.paidIn")}</th><th scope="col">{tv(GOLD_LABEL)}</th><th scope="col">{tr("YearEndTable.rd")}</th><th scope="col">{tr("YearEndTable.goldMinusRd")}</th></tr></thead><tbody>{yearEndRows.map((yearRow) => (
              <tr key={yearRow.year}><td>{tv(yearRow.year)}</td><td>{tv(formatLongDate(yearRow.as_of_date))}</td><td>{tv(formatRupees(yearRow.invested_inr))}</td><td>{tv(formatRupees(yearRow.gold_value))}</td><td>{tv(formatRupees(yearRow.rd_value))}</td><td>{tv(formatSignedRupees(yearRow.lead_inr))}</td></tr>
            ))}</tbody></table></div></CollapsiblePanel>
  );
}
