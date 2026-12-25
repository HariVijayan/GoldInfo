/**
 * Section 3: "Gold's lead over savings".
 */
import { useMemo } from "react";

import type { SavingsTimelinePoint } from "../../types/savings/savingsTypes";
import { buildLeadRatioSeries } from "../../utils/savings/savingsDashboardModel";
import { formatMultiple } from "../../utils/savingsShared/savingsFormatters";
import { AreaTrendChart } from "../common/AreaTrendChart";
import { ChartPanel } from "../common/ChartParts";
import { tr, useLanguage } from "../../i18n/translate";

/** Gold's growth divided by the savings' growth: above 1x gold is ahead. */
export function GoldLeadPanel({ timelinePoints }: { timelinePoints: SavingsTimelinePoint[] }) {
  useLanguage();
  const leadRatioSeries = useMemo(() => buildLeadRatioSeries(timelinePoints), [timelinePoints]);

  return (
    <ChartPanel
      title={tr("GoldLeadPanel.goldSLeadOverSavings")}
      subtitle={tr("GoldLeadPanel.goldSGrowthDividedBy")}
    ><AreaTrendChart
        points={leadRatioSeries}
        seriesName="Gold vs savings"
        colorVariable="var(--color-gold)"
        formatValue={formatMultiple}
        formatAxisValue={(tickValue) => `${tickValue.toFixed(1)}×`}
        baselineValue={1}
        ariaLabel={tr("GoldLeadPanel.goldSGrowthRelativeTo")}
      /></ChartPanel>
  );
}
