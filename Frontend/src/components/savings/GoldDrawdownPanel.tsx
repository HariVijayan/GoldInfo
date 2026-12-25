/**
 * Section 5: "Gold: falls from its peak".
 */
import { useMemo } from "react";

import { GOLD_LABEL } from "../../config/shared/displayLabels";
import type { SavingsTimelinePoint } from "../../types/savings/savingsTypes";
import { buildGoldDrawdown } from "../../utils/savings/savingsDashboardModel";
import { formatSignedPercent } from "../../utils/savingsShared/savingsFormatters";
import { AreaTrendChart } from "../common/AreaTrendChart";
import { ChartPanel } from "../common/ChartParts";
import { tr, useLanguage } from "../../i18n/translate";

/** How far the gold holding sat below its highest value so far. */
export function GoldDrawdownPanel({ timelinePoints }: { timelinePoints: SavingsTimelinePoint[] }) {
  useLanguage();
  const goldDrawdown = useMemo(() => buildGoldDrawdown(timelinePoints), [timelinePoints]);

  return (
    <ChartPanel
      title={tr("GoldDrawdownPanel.fallsFromItsPeak", [GOLD_LABEL])}
      subtitle={tr("GoldDrawdownPanel.howFarTheGoldHolding")}
    ><AreaTrendChart
        points={goldDrawdown.series}
        seriesName="Below peak"
        colorVariable="var(--color-negative)"
        formatValue={formatSignedPercent}
        formatAxisValue={(tickValue) => `${tickValue.toFixed(0)}%`}
        baselineValue={0}
        ariaLabel={tr("GoldDrawdownPanel.fallOfTheGoldHolding")}
      /></ChartPanel>
  );
}
