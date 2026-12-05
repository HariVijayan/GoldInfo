import { BUYING_RATING_CLASS_NAMES, BUYING_SIGNAL_EXPLANATION } from "../../../config/analysis/buyingSignalConfig";
import type { BuyingSignal, BuyingSignalWindow } from "../../../types/analysis/analysisTypes";
import { formatPercent, formatRupees } from "../../../utils/shared/formatters";

type BuyingSignalPanelProps = { buyingSignal: BuyingSignal };

function RatingPill({ window, large = false }: { window: BuyingSignalWindow; large?: boolean }) {
  return (
    <span className={`rating-pill ${BUYING_RATING_CLASS_NAMES[window.rating]}${large ? " rating-pill-large" : ""}`}>
      {window.rating}
    </span>
  );
}

/**
 * Is today a good day to buy? Today's price is compared with the average of
 * each earlier window and given a plain label. The headline is the longest
 * window the chosen period covers; every shorter window is listed below it.
 * Everything shown was calculated by the server.
 */
export function BuyingSignalPanel({ buyingSignal }: BuyingSignalPanelProps) {
  if (buyingSignal.headline === null) {
    return (
      <section className="panel buying-signal-panel span-both" aria-label="Buying signal">
        <div className="section-heading">
          <h2>Buying signal</h2>
        </div>
        <p className="buying-signal-note">
          The chosen period is too short to compare today's price with an earlier average. Choose a longer period.
        </p>
      </section>
    );
  }

  return (
    <section className="panel buying-signal-panel span-both" aria-label="Buying signal">
      <div className="section-heading">
        <h2>Buying signal</h2>
        <span className="badge badge-quiet">Today vs earlier averages</span>
      </div>

      <div className="buying-signal-headline">
        <RatingPill window={buyingSignal.headline} large />
        <p>{buyingSignal.headline.sentence}</p>
      </div>

      <ul className="buying-signal-windows" aria-label="Comparison with each earlier period">
        {buyingSignal.windows.map((window) => (
          <li key={window.window} className="buying-signal-window" title={window.sentence}>
            <span className="buying-signal-window-name">{window.window}</span>
            <RatingPill window={window} />
            <span className="buying-signal-window-gap">
              {window.direction === "level" ? "level" : `${formatPercent(window.difference_pct)} vs average`}
            </span>
            <span className="buying-signal-window-average">Average {formatRupees(window.average_price)}</span>
          </li>
        ))}
      </ul>

      <p className="buying-signal-note">{BUYING_SIGNAL_EXPLANATION}</p>
    </section>
  );
}
