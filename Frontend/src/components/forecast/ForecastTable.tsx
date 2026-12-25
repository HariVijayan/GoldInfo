/**
 * Section 9: "Weekly/Daily forecast table".
 */
import { useState } from "react";

import { GOLD_LABEL, RUPEE_SYMBOL } from "../../config/shared/displayLabels";
import type { ForecastFrequency, ForecastPoint } from "../../types/forecast/forecastTypes";
import { formatLongDate } from "../../utils/shared/chartDates";
import { formatPrice } from "../../utils/shared/formatters";
import { CollapsiblePanel } from "../common/CollapsiblePanel";
import { tr, tv, trx, useLanguage } from "../../i18n/translate";

type ForecastTableProps = {
  forecastPoints: ForecastPoint[];
  frequency: ForecastFrequency;
};

export function ForecastTable({ forecastPoints, frequency }: ForecastTableProps) {
  useLanguage();
  const [isExpanded, setIsExpanded] = useState(false);
  const periodName = frequency === "daily" ? "day" : "week";

  return (
    <CollapsiblePanel
      panelId="forecast-table"
      title={tr("ForecastTable.forecastTable", [frequency === "daily" ? tr("common.daily") : tr("common.weekly")])}
      summary={`${forecastPoints.length} ${periodName}s`}
      isExpanded={isExpanded}
      onToggle={() => setIsExpanded((wasExpanded) => !wasExpanded)}
    ><div className="table-scroll table-scroll-tall"><table className="data-table"><thead><tr><th scope="col">{tv(periodName === "day" ? "Day" : "Week")}</th><th scope="col">{tr("ForecastTable.date")}</th><th scope="col">{trx("ForecastTable.usdOz", [tv(GOLD_LABEL)])}</th><th scope="col">{trx("common.usdInr", [tv(RUPEE_SYMBOL)])}</th><th scope="col">{tv(GOLD_LABEL)}{" "}({tv(RUPEE_SYMBOL)}/g)</th></tr></thead><tbody>{forecastPoints.map((forecastPoint) => (
              <tr key={forecastPoint.step}><td>{tv(forecastPoint.step)}</td><td>{tv(formatLongDate(forecastPoint.date))}</td><td>{tv(formatPrice(forecastPoint.gold_usd_per_ounce))}</td><td>{tv(RUPEE_SYMBOL)}{tv(formatPrice(forecastPoint.inr_per_usd))}</td><td>{tv(RUPEE_SYMBOL)}{tv(formatPrice(forecastPoint.gold_inr_per_gram))}</td></tr>
            ))}</tbody></table></div></CollapsiblePanel>
  );
}
