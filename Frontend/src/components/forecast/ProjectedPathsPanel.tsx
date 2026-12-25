/**
 * Section 3: "Projected paths, side by side".
 */
import type { ComponentProps } from "react";

import { GOLD_LABEL, INR_LABEL } from "../../config/shared/displayLabels";
import { ChartPanel } from "../common/ChartParts";
import { IndexedComparisonChart } from "../common/IndexedComparisonChart";
import { tr, useLanguage } from "../../i18n/translate";

type ProjectedPathsPanelProps = {
  indexedPath: ComponentProps<typeof IndexedComparisonChart>["points"];
  anchorDate: string;
};

/** All three prices on one scale, each starting at 100 on the latest data. */
export function ProjectedPathsPanel({ indexedPath, anchorDate }: ProjectedPathsPanelProps) {
  useLanguage();
  return (
    <ChartPanel
      title={tr("ProjectedPathsPanel.projectedPathsSideBySide")}
      subtitle={tr("ProjectedPathsPanel.everyLineStartsAt100", [GOLD_LABEL, INR_LABEL])}
    ><IndexedComparisonChart
        points={indexedPath}
        markerDate={anchorDate}
        markerLabel="Latest data"
        ariaLabel={tr("ProjectedPathsPanel.lineChartComparingTheForecast")}
      /></ChartPanel>
  );
}
