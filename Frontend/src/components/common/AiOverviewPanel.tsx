/**
 * AI Overview panel, shared by every function: the written summary, or why there is none.
 */
import { Sparkles } from "lucide-react";
import type { AiOverview } from "../../types/shared/aiOverviewTypes";
import type { PriceView } from "../../types/shared/retailPricingTypes";
import { translateOr, tr, tv, trx, useLanguage } from "../../i18n/translate";

type AiOverviewPanelProps = {
  aiOverview: AiOverview;
  priceView: PriceView;
};

const VIEW_LABELS: Record<PriceView, string> = { original: "Original", retail: "Retail" };

/**
 * The AI-written summary every tab shows first. The text only restates the
 * statistics below it, which were all calculated before the model was asked.
 *
 * The overview is optional. When the user turned it off nothing is shown.
 * When no model could write it, the panel says so and why, and the statistics
 * below remain complete. The text spans the full width of both dashboard
 * columns.
 */
export function AiOverviewPanel({ aiOverview, priceView }: AiOverviewPanelProps) {
  useLanguage();
  // The user turned the overview off: show only the statistics.
  if (aiOverview.status === "skipped") return null;

  const overviewText = aiOverview.status === "generated" ? aiOverview.views[priceView] : undefined;

  if (!overviewText) {
    return (
      <section className="panel ai-overview span-both" aria-label={tr("common.aiOverview")}><div className="section-heading"><h2><Sparkles aria-hidden="true" />{tr("common.aiOverview")}</h2><span className="badge badge-quiet">{tr("common.notAvailable")}</span></div><p className="ai-overview-notice" role="status">{trx("AiOverviewPanel.theStatisticsBelowAreComplete", [translateOr(aiOverview.message ?? "No overview was written for this run.", "fallback.error")])}</p></section>
    );
  }

  const overviewParagraphs = overviewText.split(/\n{2,}/).filter(Boolean);

  return (
    <section className="panel ai-overview span-both" aria-label={tr("common.aiOverview")}><div className="section-heading"><h2><Sparkles aria-hidden="true" />{tr("common.aiOverview")}</h2><div className="ai-overview-tags"><span className="badge badge-view">{trx("AiOverviewPanel.prices", [tv(VIEW_LABELS[priceView])])}</span>{aiOverview.model && <span className="badge badge-quiet">{aiOverview.model}</span>}</div></div><div className="ai-overview-text">{overviewParagraphs.map((paragraphText, paragraphIndex) => (
          <p key={paragraphIndex}>{paragraphText}</p>
        ))}</div></section>
  );
}
