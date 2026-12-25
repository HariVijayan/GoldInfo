import { ExternalLink } from "lucide-react";
import { useState } from "react";
import type { TrendPeriod } from "../../types/trend/trendTypes";
import { CollapsiblePanel } from "../common/CollapsiblePanel";
import { ConfidenceInfo } from "./ConfidenceInfo";
import { tv, tr, trx, dateLocale, useLanguage } from "../../i18n/translate";

const NO_ARTICLE_MESSAGES: Record<TrendPeriod["news_status"], string> = {
  found: "",
  none_relevant: "We couldn't find any relevant information for this period.",
  unavailable: "Google News could not be reached for this period. Run the analysis again to retry.",
};

function formatDate(isoDate: string): string {
  return new Date(`${isoDate}T00:00:00`).toLocaleDateString(dateLocale(), { day: "numeric", month: "short", year: "numeric" });
}

function formatRupees(price: number): string {
  return `₹${price.toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;
}

type TrendPeriodCardProps = {
  period: TrendPeriod;
  /** 1 for original prices, above 1 when the retail charge applies. */
  priceMultiplier: number;
  isExpandedAtFirst: boolean;
  minimumConfidencePct: number;
};

/** One spike or fall: its trend period, its move and the headlines from that time. */
export function TrendPeriodCard({ period, priceMultiplier, isExpandedAtFirst, minimumConfidencePct }: TrendPeriodCardProps) {
  useLanguage();
  const [isExpanded, setIsExpanded] = useState(isExpandedAtFirst);
  const isSpike = period.direction === "spike";
  const movePct = `${isSpike ? "+" : ""}${period.move_pct.toFixed(2)}%`;

  const endpoint = (date: string, price: number) => (
    <span className="trend-endpoint"><span>{tv(formatDate(date))}</span><span className="trend-price">{tv(formatRupees(price * priceMultiplier))}</span></span>
  );

  return (
    <CollapsiblePanel
      panelId={`trend-${period.direction}-${period.inference_date}`}
      title={
        <span className="trend-range">{tv(endpoint(period.trend_start_date, period.start_price))}<span className="trend-to">{tr("TrendPeriodCard.to")}</span>{tv(endpoint(period.inference_date, period.inference_price))}</span>
      }
      statusBadge={<span className={`trend-move trend-move-${period.direction}`}>{tv(movePct)}</span>}
      isExpanded={isExpanded}
      onToggle={() => setIsExpanded((current) => !current)}
    ><p className="trend-facts">{trx("TrendPeriodCard.overSessionPricesArePer", [tv(isSpike ? "Rose" : "Fell"), tv(period.trend_sessions), tv(period.trend_sessions === 1 ? "" : "s")])}</p>{period.articles.length > 0 && <ConfidenceInfo minimumPct={minimumConfidencePct} />}{period.articles.length === 0 ? (
        <p className="trend-empty">{tv(NO_ARTICLE_MESSAGES[period.news_status])}</p>
      ) : (
        <ul className="trend-articles">{period.articles.map((article) => (
            <li key={article.link}><div><a href={article.link} target="_blank" rel="noopener noreferrer">{article.title}<ExternalLink aria-hidden="true" /></a><p className="trend-article-source"><span className="trend-publisher">{article.publisher}</span>, {formatDate(article.published_date)}</p></div><div className="trend-confidence"><strong>{Math.round(article.confidence_pct)}%</strong><meter min={0} max={100} value={article.confidence_pct} aria-label={tr("TrendPeriodCard.relevanceConfidence")} /></div></li>
          ))}</ul>
      )}</CollapsiblePanel>
  );
}
