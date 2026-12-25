/**
 * Roughly how far through a run each server message is, weighted by how long
 * the work after it usually takes. An estimate for the reader, not a measure.
 * Patterns match the server's English messages.
 */
type Milestone = [RegExp, ...number[]];

const SHARED: Milestone[] = [
  [/AI Overview (is turned off|skipped|written)|could not be written/i, 96],
  [/AI Overview|Ollama|\bmodel '/i, 68],
  [/completed\.$/i, 100],
];

export const PROGRESS_MILESTONES: Record<string, Milestone[]> = {
  analysis: [
    [/analysis started/, 4], [/Retrieving gold futures/, 8], [/Gold history retrieved/, 30],
    [/Retrieving USD\/INR/, 34], [/USD\/INR history retrieved/, 50], [/Converting/, 53],
    [/aligned successfully/, 56], [/descriptive statistics/, 58], [/statistics calculated/, 61],
    [/Comparing today/, 62], [/Buying signal/, 64],
  ],
  trend: [
    [/analysis started/, 3], [/Retrieving gold and USD/, 6], [/observations ready/, 28],
    [/Found \d+ spike/, 32], [/Searching the news/, 36], [/News could not/, 62],
  ],
  savings: [
    [/comparison started/, 4], [/Loading the maximum/, 8], [/Price history ready/, 44],
    [/Valuing the gold/, 48], [/Comparison calculated/, 60], [/statistics are final/, 64],
  ],
  "savings-monthly": [
    [/comparison started/, 4], [/Loading the maximum/, 8], [/Price history ready/, 40], [/Choosing the monthly/, 43],
    [/installments scheduled/, 48], [/Valuing the gold/, 52], [/Comparison calculated/, 60],
    [/statistics are final/, 64],
  ],
  forecast: [
    [/Forecast started/, 3], [/Retrieving the maximum/, 5], [/Price history retrieved/, 20], [/Converting/, 22],
    [/Aligned \d+/, 24], [/Building the/, 26, 36, 46], [/Training data ready/, 28, 38, 48],
    [/Training the/, 30, 40, 50], [/Forecast calculated/, 36, 46, 54], [/walk-forward/, 56],
    [/Backtest finished|backtest failed/, 62], [/statistics are final/, 64],
  ],
};

export function reachedPercent(featureId: string, messages: string[]): number {
  const milestones = [...SHARED, ...(PROGRESS_MILESTONES[featureId] ?? [])];
  const seen = new Map<RegExp, number>();
  let reached = 2;
  for (const message of messages) {
    const hit = milestones.find(([pattern]) => pattern.test(message));
    if (!hit) continue;
    const [pattern, ...percents] = hit;
    const occurrence = seen.get(pattern) ?? 0;
    seen.set(pattern, occurrence + 1);
    reached = Math.max(reached, percents[Math.min(occurrence, percents.length - 1)]);
  }
  return reached;
}
