import { useCallback, useState } from "react";
import type { BuyingBenchmarks } from "../../types/analysis/analysisTypes";
import { areBenchmarksEqual } from "../../utils/analysis/buyingSignalBenchmarks";

/**
 * The benchmarks the buying signal is labelled with. Until the user changes
 * them they are the server's defaults (from the latest result); once changed
 * they stay, across new runs, until reset. Changing them never calls the
 * server: the results already carry everything needed to relabel.
 */
export function useBuyingBenchmarks(serverDefaults: BuyingBenchmarks | null) {
  const [customBenchmarks, setCustomBenchmarks] = useState<BuyingBenchmarks | null>(null);

  const benchmarks = customBenchmarks ?? serverDefaults;

  const changeBenchmarks = useCallback(
    (nextBenchmarks: BuyingBenchmarks) => {
      // Setting them back to the defaults is the same as never having changed them.
      setCustomBenchmarks(serverDefaults && areBenchmarksEqual(nextBenchmarks, serverDefaults) ? null : nextBenchmarks);
    },
    [serverDefaults]
  );

  const resetBenchmarks = useCallback(() => setCustomBenchmarks(null), []);

  return {
    /** What the labels use now. Null before the first result. */
    benchmarks,
    /** The server's defaults, for the reset button. Null before the first result. */
    serverDefaults,
    isCustom: customBenchmarks !== null,
    changeBenchmarks,
    resetBenchmarks,
  };
}

export type BuyingBenchmarkControls = ReturnType<typeof useBuyingBenchmarks>;
