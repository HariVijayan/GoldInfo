/**
 * Section 7: "Every installment".
 */
import { useState } from "react";

import type { MonthlyInstallmentRow } from "../../types/savingsMonthly/savingsMonthlyTypes";
import { formatMonthLabel } from "../../utils/savingsMonthly/savingsMonthlyFormatters";
import { formatGrams } from "../../utils/savingsShared/savingsFormatters";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatRupees } from "../../utils/shared/formatters";
import { CollapsiblePanel } from "../common/CollapsiblePanel";
import { tr, tv, useLanguage } from "../../i18n/translate";

export function InstallmentsTable({ installments }: { installments: MonthlyInstallmentRow[] }) {
  useLanguage();
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <CollapsiblePanel
      panelId="monthly-installments-table"
      title={tr("InstallmentsTable.everyInstallment")}
      summary={tr("InstallmentsTable.monthsWithTheDayEach", [installments.length])}
      isExpanded={isExpanded}
      onToggle={() => setIsExpanded((wasExpanded) => !wasExpanded)}
    ><div className="table-scroll table-scroll-tall"><table className="data-table"><thead><tr><th scope="col">{tr("InstallmentsTable.month")}</th><th scope="col">{tr("InstallmentsTable.rdPaidOn")}</th><th scope="col">{tr("common.goldBoughtOn")}</th><th scope="col">{tr("InstallmentsTable.pricePaidAGram")}</th><th scope="col">{tr("InstallmentsTable.grams")}</th><th scope="col">{tr("InstallmentsTable.goldWorthNow")}</th><th scope="col">{tr("InstallmentsTable.rdWorthNow")}</th><th scope="col">{tr("common.ahead")}</th></tr></thead><tbody>{installments.map((installment) => (
              <tr key={installment.month}><td>{tv(formatMonthLabel(installment.month))}</td><td>{tv(formatLongDate(installment.rd_deposit_date))}</td><td>{tv(formatLongDate(installment.gold_buy_date))}</td><td>{tv(formatRupees(installment.price_paid_per_gram))}</td><td>{tv(formatGrams(installment.grams_bought))}</td><td>{tv(formatRupees(installment.gold_value_now))}</td><td>{tv(formatRupees(installment.rd_value_now))}</td><td>{tv(installment.gold_ahead ? "Gold" : "RD")}</td></tr>
            ))}</tbody></table></div></CollapsiblePanel>
  );
}
