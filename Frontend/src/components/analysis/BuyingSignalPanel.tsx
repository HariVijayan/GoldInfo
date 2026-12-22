/**
 * Section 2: Buying signal.
 */
import { useMemo, useState } from "react";
import {
  BENCHMARK_FIELDS,
  BUYING_RATING_CLASS_NAMES,
  BUYING_SIGNAL_EXPLANATION,
} from "../../config/analysis/buyingSignalConfig";
import type { BuyingBenchmarkControls } from "../../hooks/analysis/useBuyingBenchmarks";
import type { BuyingBenchmarks, BuyingSignal, BuyingSignalWindow } from "../../types/analysis/analysisTypes";
import {
  applyBenchmarks,
  checkBenchmarkInputs,
  type BenchmarkKey,
} from "../../utils/analysis/buyingSignalBenchmarks";
import { formatPercent, formatRupees } from "../../utils/shared/formatters";

type BuyingSignalPanelProps = {
  /** The results as the server sent them, labelled with its default benchmarks. */
  buyingSignal: BuyingSignal;
  benchmarkControls: BuyingBenchmarkControls;
};

function RatingPill({ window, large = false }: { window: BuyingSignalWindow; large?: boolean }) {
  return (
    <span className={`rating-pill ${BUYING_RATING_CLASS_NAMES[window.rating]}${large ? " rating-pill-large" : ""}`}>
      {window.rating}
    </span>
  );
}

function toInputTexts(benchmarks: BuyingBenchmarks): Record<BenchmarkKey, string> {
  return {
    best_pct: String(benchmarks.best_pct),
    good_pct: String(benchmarks.good_pct),
    bad_pct: String(benchmarks.bad_pct),
    terrible_pct: String(benchmarks.terrible_pct),
  };
}

/**
 * The four benchmark boxes. Each valid change relabels the results at once;
 * an invalid one says what to fix and leaves the labels as they were.
 */
function BenchmarkForm({ controls, benchmarks }: { controls: BuyingBenchmarkControls; benchmarks: BuyingBenchmarks }) {
  const [inputTexts, setInputTexts] = useState<Record<BenchmarkKey, string>>(() => toInputTexts(benchmarks));
  const [errorMessage, setErrorMessage] = useState("");

  function handleChange(key: BenchmarkKey, value: string) {
    const nextTexts = { ...inputTexts, [key]: value };
    setInputTexts(nextTexts);

    const check = checkBenchmarkInputs(nextTexts);
    setErrorMessage(check.errorMessage);
    if (check.benchmarks !== null) controls.changeBenchmarks(check.benchmarks);
  }

  return (
    <div className="benchmark-form">
      <ul className="benchmark-fields">
        {BENCHMARK_FIELDS.map((field) => {
          const inputId = `benchmark-${field.key}`;
          return (
            <li key={field.key} className="benchmark-field">
              <label htmlFor={inputId}>
                <span className={`rating-pill ${BUYING_RATING_CLASS_NAMES[field.label]}`}>{field.label}</span>
                <span className="benchmark-lead">{field.lead}</span>
              </label>
              <span className="benchmark-input-group">
                <input
                  id={inputId}
                  className="field-input benchmark-input"
                  type="number"
                  inputMode="decimal"
                  min="0"
                  step="any"
                  value={inputTexts[field.key]}
                  aria-invalid={errorMessage !== ""}
                  onChange={(event) => handleChange(field.key, event.target.value)}
                />
                <span aria-hidden="true">%</span>
              </span>
              <span className="benchmark-tail">{field.tail}</span>
            </li>
          );
        })}
      </ul>
      <p className="benchmark-okay">
        <span className={`rating-pill ${BUYING_RATING_CLASS_NAMES.Okay}`}>Okay</span> everything in between.
      </p>
      {errorMessage !== "" && (
        <p className="field-hint field-hint-error" role="alert">
          {errorMessage}
        </p>
      )}
    </div>
  );
}

/**
 * Is today a good day to buy? Today's price is compared with the average of
 * each earlier window and given a plain label. The headline is the longest
 * window the chosen period covers; every shorter window is listed below it.
 *
 * The server calculated how far today's price is from each average. The
 * labels are only that gap compared with the benchmarks, so the user can set
 * their own and the labels change here, at once, without a new request.
 */
export function BuyingSignalPanel({ buyingSignal, benchmarkControls }: BuyingSignalPanelProps) {
  const activeBenchmarks = benchmarkControls.benchmarks ?? buyingSignal.benchmarks;
  const [resetCount, setResetCount] = useState(0);

  const labelledSignal = useMemo(
    () => applyBenchmarks(buyingSignal, activeBenchmarks),
    [buyingSignal, activeBenchmarks]
  );

  if (labelledSignal.headline === null) {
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

  function handleReset() {
    benchmarkControls.resetBenchmarks();
    setResetCount((count) => count + 1);
  }

  return (
    <section className="panel buying-signal-panel span-both" aria-label="Buying signal">
      <div className="section-heading">
        <h2>Buying signal</h2>
        <span className="badge badge-quiet">{benchmarkControls.isCustom ? "Your benchmarks" : "Default benchmarks"}</span>
      </div>

      <div className="buying-signal-headline">
        <RatingPill window={labelledSignal.headline} large />
        <p>{labelledSignal.headline.sentence}</p>
      </div>

      <div className="benchmark-panel">
        <div className="benchmark-heading">
          <h3>What counts as Best or Terrible?</h3>
          <button type="button" className="secondary-button" onClick={handleReset} disabled={!benchmarkControls.isCustom}>
            Reset to defaults
          </button>
        </div>
        <BenchmarkForm
          key={`${resetCount}-${JSON.stringify(buyingSignal.benchmarks)}`}
          controls={benchmarkControls}
          benchmarks={activeBenchmarks}
        />
      </div>

      <ul className="buying-signal-windows" aria-label="Comparison with each earlier period">
        {labelledSignal.windows.map((window) => (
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
