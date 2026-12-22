import { useState } from "react";
import type { TrendPeriod } from "../../types/trend/trendTypes";
import { CollapsiblePanel } from "../common/CollapsiblePanel";

const NO_ARTICLE_MESSAGES: Record<TrendPeriod["news_status"], string> = {
  found: "",
  none_relevant: "No headline from this period scored high enough to show.",
  unavailable: "Google News could not be reached for this period. Run the analysis again to retry.",
};

function formatDate(isoDate: string): string {
  return new Date(`${isoDate}T00:00:00`).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
}

function formatRupees(price: number): string {
  return `₹${price.toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;
}

type TrendPeriodCardProps = {
  period: TrendPeriod;
  /** 1 for original prices, above 1 when the retail charge applies. */
  priceMultiplier: number;
  isExpandedAtFirst: boolean;
};

/** One spike or fall: its trend period, its move and the headlines from that time. */
export function TrendPeriodCard({ period, priceMultiplier, isExpandedAtFirst }: TrendPeriodCardProps) {
  const [isExpanded, setIsExpanded] = useState(isExpandedAtFirst);
  const isSpike = period.direction === "spike";
  const movePct = `${isSpike ? "+" : ""}${period.move_pct.toFixed(2)}%`;

  return (
    <CollapsiblePanel
      panelId={`trend-${period.inference_date}`}
      title={`${isSpike ? "Spike" : "Fall"} to ${formatDate(period.inference_date)}`}
      statusBadge={<span className={`trend-move trend-move-${period.direction}`}>{movePct}</span>}
      summary={`${period.articles.length} headline${period.articles.length === 1 ? "" : "s"}`}
      isExpanded={isExpanded}
      onToggle={() => setIsExpanded((current) => !current)}
    >
      <p className="trend-facts">
        Trend period {formatDate(period.trend_start_date)} to {formatDate(period.trend_end_date)} (
        {period.trend_sessions} session{period.trend_sessions === 1 ? "" : "s"}), turning on{" "}
        {formatDate(period.inference_date)}. Price per gram went from {formatRupees(period.start_price * priceMultiplier)}{" "}
        to {formatRupees(period.inference_price * priceMultiplier)}.
      </p>

      {period.articles.length === 0 ? (
        <p className="trend-empty">{NO_ARTICLE_MESSAGES[period.news_status]}</p>
      ) : (
        <ul className="trend-articles">
          {period.articles.map((article) => (
            <li key={article.link}>
              <div>
                <a href={article.link} target="_blank" rel="noopener noreferrer">
                  {article.title}
                </a>
                <p className="trend-article-source">
                  {article.publisher}, {formatDate(article.published_date)}
                </p>
              </div>
              <div className="trend-confidence">
                <strong>{Math.round(article.confidence_pct)}%</strong>
                <meter min={0} max={100} value={article.confidence_pct} aria-label="Relevance confidence" />
                <span>confidence</span>
              </div>
            </li>
          ))}
        </ul>
      )}
    </CollapsiblePanel>
  );
}
