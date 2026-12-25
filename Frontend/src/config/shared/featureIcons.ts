import { CalendarClock, ChartNoAxesCombined, IndianRupee, PiggyBank, Telescope, type LucideIcon } from "lucide-react";
import type { FeatureId } from "../../types/shared/featureTypes";

export const FEATURE_ICONS: Record<FeatureId, LucideIcon> = {
  analysis: IndianRupee,
  trend: ChartNoAxesCombined,
  savings: PiggyBank,
  "savings-monthly": CalendarClock,
  forecast: Telescope,
};
