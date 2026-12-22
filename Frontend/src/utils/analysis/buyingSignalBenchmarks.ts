import type {
  BuyingBenchmarks,
  BuyingRating,
  BuyingSignal,
  BuyingSignalWindow,
} from "../../types/analysis/analysisTypes";

/**
 * Relabels the buying signal with the user's own benchmarks. The server sends
 * how far today's price is from each earlier average; the label is only a
 * comparison of that gap with the benchmarks, so changing a benchmark needs no
 * new request. The rules mirror Backend/main/services/analysis/analysis_buying_signal.py.
 */

// A gap computed from two floats can miss a benchmark by a hair. Same value as the backend.
const BENCHMARK_TOLERANCE_PCT = 1e-9;

// A gap smaller than this (in percent) is described as "about the same".
const LEVEL_DIFFERENCE_PCT = 0.05;

const FULL_PERIOD_LABEL = "full period";

export type BenchmarkKey = keyof BuyingBenchmarks;

export const BENCHMARK_KEYS: BenchmarkKey[] = ["best_pct", "good_pct", "bad_pct", "terrible_pct"];

/** The label for a price that is differencePct above (+) or below (-) the average. */
export function rateDifference(differencePct: number, benchmarks: BuyingBenchmarks): BuyingRating {
  const cheaperByPct = -differencePct + BENCHMARK_TOLERANCE_PCT;
  const pricierByPct = differencePct + BENCHMARK_TOLERANCE_PCT;

  if (cheaperByPct >= benchmarks.best_pct) return "Best";
  if (cheaperByPct >= benchmarks.good_pct) return "Good";
  if (pricierByPct >= benchmarks.terrible_pct) return "Terrible";
  if (pricierByPct >= benchmarks.bad_pct) return "Bad";
  return "Okay";
}

/** The plain sentence for one comparison, worded exactly like the server's. */
export function describeBuyingComparison(
  window: Pick<BuyingSignalWindow, "label" | "difference_pct">,
  rating: BuyingRating
): string {
  const differencePct = window.difference_pct;
  let gapText: string;
  if (Math.abs(differencePct) < LEVEL_DIFFERENCE_PCT) gapText = "about the same as";
  else if (differencePct < 0) gapText = `${Math.abs(differencePct).toFixed(1)}% cheaper compared to`;
  else gapText = `${differencePct.toFixed(1)}% pricier compared to`;

  const prefix =
    window.label === FULL_PERIOD_LABEL ? "Compared to the full period" : `Compared to the previous ${window.label}`;
  return `${prefix}, today's price is ${rating} for buying gold as gold is ${gapText} the average of that period.`;
}

/** The same results, labelled with the given benchmarks. */
export function applyBenchmarks(buyingSignal: BuyingSignal, benchmarks: BuyingBenchmarks): BuyingSignal {
  const windows = buyingSignal.windows.map((window) => {
    const rating = rateDifference(window.difference_pct, benchmarks);
    return { ...window, rating, sentence: describeBuyingComparison(window, rating) };
  });
  return { ...buyingSignal, benchmarks, windows, headline: windows.length > 0 ? windows[windows.length - 1] : null };
}

export function areBenchmarksEqual(first: BuyingBenchmarks, second: BuyingBenchmarks): boolean {
  return BENCHMARK_KEYS.every((key) => first[key] === second[key]);
}

export type BenchmarkCheck = { benchmarks: BuyingBenchmarks; errorMessage: "" } | { benchmarks: null; errorMessage: string };

/** Reads the four text inputs. Returns the benchmarks, or a message saying what to fix. */
export function checkBenchmarkInputs(inputs: Record<BenchmarkKey, string>): BenchmarkCheck {
  const parsed = {} as BuyingBenchmarks;
  for (const key of BENCHMARK_KEYS) {
    const value = Number(inputs[key].trim());
    if (inputs[key].trim() === "" || !Number.isFinite(value) || value <= 0) {
      return { benchmarks: null, errorMessage: "Enter a number above 0 in every box." };
    }
    parsed[key] = value;
  }
  if (parsed.good_pct > parsed.best_pct) {
    return { benchmarks: null, errorMessage: "Good cannot be more than Best. Best is the stronger label." };
  }
  if (parsed.bad_pct > parsed.terrible_pct) {
    return { benchmarks: null, errorMessage: "Bad cannot be more than Terrible. Terrible is the stronger label." };
  }
  return { benchmarks: parsed, errorMessage: "" };
}
