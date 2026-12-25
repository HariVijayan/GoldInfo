/**
 * Small pieces shared by every chart: the panel around it, its sections, the empty message, the legend and the tooltips.
 */
import type { CSSProperties, ReactNode } from "react";

import type { ChartTooltipEntry, LegendItem, ToneBarDatum } from "../../types/shared/chartTypes";
import { tv, useLanguage } from "../../i18n/translate";

type ChartPanelProps = {
  title: string;
  subtitle?: string;
  /** Rendered on the right of the heading, for example a filter. */
  controls?: ReactNode;
  /**
   * "full" spans both dashboard columns (every chart). "single" stays in one
   * column, for statistics and other text-heavy panels.
   */
  span?: "full" | "single";
  children: ReactNode;
};

/** Shared frame so every chart has the same heading, spacing, and padding. */
export function ChartPanel({ title, subtitle, controls, span = "full", children }: ChartPanelProps) {
  useLanguage();
  const className = span === "full" ? "panel chart-panel span-both" : "panel chart-panel";

  return (
    <section className={className} aria-label={tv(title)}><header className="chart-panel-header"><div className="chart-panel-titles"><h2>{tv(title)}</h2>{subtitle && <p>{tv(subtitle)}</p>}</div>{tv(controls)}</header>{children}</section>
  );
}

type ChartPanelSectionProps = {
  title: string;
  subtitle?: string;
  children: ReactNode;
};

/** One chart inside a panel that groups several related charts. */
export function ChartPanelSection({ title, subtitle, children }: ChartPanelSectionProps) {
  useLanguage();
  return (
    <div className="chart-panel-section"><div className="chart-panel-titles"><h3>{tv(title)}</h3>{subtitle && <p>{tv(subtitle)}</p>}</div>{children}</div>
  );
}

/** Shown in place of a chart when the data cannot support it. */
export function ChartEmptyMessage({ message }: { message: string }) {
  useLanguage();
  return (
    <p className="chart-empty" role="status">{tv(message)}</p>
  );
}

/** Decorative: the same information is in the chart's accessible label. */
export function ChartLegend({ items }: { items: LegendItem[] }) {
  useLanguage();
  return (
    <ul className="chart-legend" aria-hidden="true">{items.map((item) => (
        <li key={item.label}><span
            className={`legend-swatch legend-${item.variant}`}
            style={{ "--swatch-color": item.colorVariable } as CSSProperties}
          />{tv(item.label)}</li>
      ))}</ul>
  );
}

type LineValueTooltipProps = {
  active?: boolean;
  payload?: ReadonlyArray<ChartTooltipEntry>;
  label?: string | number;
  formatLabel: (label: string) => string;
  formatValue: (value: number, entryName: string) => string;
};

/** Tooltip for charts with a dated x axis: lists every series at that date. */
export function LineValueTooltip({
  active,
  payload,
  label,
  formatLabel,
  formatValue,
}: LineValueTooltipProps) {
  useLanguage();
  if (!active || !payload || payload.length === 0 || label === undefined) return null;

  const visibleEntries = payload.filter(
    (entry) => typeof entry.value === "number" && Number.isFinite(entry.value)
  );
  if (visibleEntries.length === 0) return null;

  return (
    <div className="chart-tooltip"><p className="chart-tooltip-date">{tv(formatLabel(String(label)))}</p>{visibleEntries.map((entry) => {
        const entryName = String(entry.name ?? "");
        return (
          <p key={entryName} className="chart-tooltip-row"><span
              className="chart-tooltip-swatch"
              style={{ backgroundColor: entry.stroke ?? entry.color }}
              aria-hidden="true"
            /><span className="chart-tooltip-name">{tv(entryName)}</span><strong>{tv(formatValue(entry.value as number, entryName))}</strong></p>
        );
      })}</div>
  );
}

type BarValueTooltipProps = {
  active?: boolean;
  payload?: ReadonlyArray<ChartTooltipEntry>;
  seriesName: string;
  formatValue: (value: number) => string;
};

/** Tooltip for bar charts: the bar's label, value, and optional detail line. */
export function BarValueTooltip({ active, payload, seriesName, formatValue }: BarValueTooltipProps) {
  useLanguage();
  if (!active || !payload || payload.length === 0) return null;

  const bar = payload[0].payload as ToneBarDatum;

  return (
    <div className="chart-tooltip"><p className="chart-tooltip-date">{tv(bar.label)}</p><p>{tv(seriesName)}: <strong>{tv(formatValue(bar.value))}</strong></p>{bar.detail && <small>{tv(bar.detail)}</small>}</div>
  );
}
