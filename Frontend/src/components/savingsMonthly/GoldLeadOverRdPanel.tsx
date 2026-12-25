/**
 * Section 3: "Gold's lead over the RD".
 */
import { useMemo } from "react";

import type { MonthlyTimelinePoint } from "../../types/savingsMonthly/savingsMonthlyTypes";
import { buildGoldLeadSeries } from "../../utils/savingsMonthly/savingsMonthlyDashboardModel";
import { formatSignedRupees } from "../../utils/savingsMonthly/savingsMonthlyFormatters";
import { formatCompactRupees } from "../../utils/savingsShared/savingsFormatters";
import { AreaTrendChart } from "../common/AreaTrendChart";
import { ChartPanel } from "../common/ChartParts";
import { tr, useLanguage } from "../../i18n/translate";

/** Gold portfolio minus RD balance, in rupees. */
export function GoldLeadOverRdPanel({ timelinePoints }: { timelinePoints: MonthlyTimelinePoint[] }) {
  useLanguage();
  const leadSeries = useMemo(() => buildGoldLeadSeries(timelinePoints), [timelinePoints]);

  return (
    <ChartPanel
      title={tr("GoldLeadOverRdPanel.goldSLeadOverThe")}
      subtitle={tr("GoldLeadOverRdPanel.goldPortfolioMinusRdBalance")}
    ><AreaTrendChart
        points={leadSeries}
        seriesName="Gold minus RD"
        colorVariable="var(--color-gold)"
        formatValue={formatSignedRupees}
        formatAxisValue={formatCompactRupees}
        baselineValue={0}
        ariaLabel={tr("GoldLeadOverRdPanel.goldPortfolioValueMinusThe")}
      /></ChartPanel>
  );
}
