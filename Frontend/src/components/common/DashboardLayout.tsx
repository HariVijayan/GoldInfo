/**
 * Layout pieces every dashboard is built from: the grid, a titled section, the key findings list and a single metric card.
 */
import type { ReactNode } from "react";

import type { ChangeTone } from "../../types/shared/chartTypes";
import { tr, tv, useLanguage } from "../../i18n/translate";

/**
 * The result area of every tab: a two-column grid on wide screens that
 * becomes one column on narrow ones (breakpoint in styles/dashboard.css).
 * Direct children decide how wide they are:
 *   - charts, the AI overview and tables span both columns;
 *   - statistics and other text-heavy panels take one column and sit side
 *     by side.
 */
export function DashboardGrid({ children }: { children: ReactNode }) {
  useLanguage();
  return <div className="dashboard-grid">{children}</div>;
}

type DashboardSectionProps = {
  /** "full" spans both columns, "single" takes one. */
  span: "full" | "single";
  children: ReactNode;
};

/** Sets how many columns of the DashboardGrid its content takes. */
export function DashboardSection({ span, children }: DashboardSectionProps) {
  useLanguage();
  return <div className={span === "full" ? "dashboard-section span-both" : "dashboard-section"}>{children}</div>;
}

type KeyFindingsPanelProps = { findings: string[] };

/** A short bulleted list of what the numbers say, in plain language. One column wide. */
export function KeyFindingsPanel({ findings }: KeyFindingsPanelProps) {
  useLanguage();
  return (
    <section className="panel" aria-label={tr("DashboardLayout.keyFindings")}><h2 className="section-heading-text">{tr("DashboardLayout.keyFindings")}</h2><ul className="takeaway-list">{findings.map((finding) => (
          <li key={finding}>{tv(finding)}</li>
        ))}</ul></section>
  );
}

type MetricCardProps = {
  metricTitle: string;
  metricValue: string;
  metricCaption?: string;
  changeTone?: ChangeTone;
};

export function MetricCard({
  metricTitle,
  metricValue,
  metricCaption,
  changeTone = "neutral",
}: MetricCardProps) {
  useLanguage();
  return (
    <article className="metric-card"><h3>{tv(metricTitle)}</h3><p className={`metric-value tone-${changeTone}`}>{tv(metricValue)}</p>{metricCaption && <small>{tv(metricCaption)}</small>}</article>
  );
}
