import type { FeatureId } from "../../types/shared/featureTypes";

/**
 * What each tab does, written once and shown as-is. It is static on purpose:
 * it describes the method, not any particular result. If a backend pipeline
 * changes, update the matching entry here.
 */
export type ProcedureContent = {
  purpose: string;
  goesIn: string[];
  steps: string[];
  comesOut: string[];
};

export const PROCEDURE_CONTENT: Record<FeatureId, ProcedureContent> = {
  analysis: {
    purpose:
      "See how the price of gold in rupees per gram has moved over a period you choose, with a short written summary from an AI model when one is available.",
    goesIn: [
      "A history period, from 1 month to the longest available.",
      "The retail charge, and the AI model that writes the overview (or no AI Overview at all), both in the header.",
    ],
    steps: [
      "Download gold futures prices (US dollars per troy ounce) and the USD to INR exchange rate.",
      "Line up the dates, then convert to rupees per gram.",
      "Calculate the statistics: latest price, recent changes, highest and lowest, and where the price sits in its range. This is done twice: once for the original price and once with the retail charge added.",
      "Compare today's price with the average price of each earlier period (a week, a month, a year and so on, as far back as the data goes) and give each comparison a plain label from Best to Terrible.",
      "Only after all of that is done, the app checks whether an AI model is available. If it is, it writes one overview for each view from the finished statistics. It does not calculate or invent figures. If no model is available, you still get every statistic.",
    ],
    comesOut: [
      "An AI Overview in plain language, when a model is available.",
      "A buying signal: whether today's price is Best, Good, Okay, Bad or Terrible for buying against each earlier period.",
      "Charts for price, what moved it, drawdown, volatility, period changes, daily moves and seasonality, with a time range control.",
      "Key statistics, and downloadable files with the data.",
    ],
  },
  trend: {
    purpose: "Find the sharp rises and falls in the rupee gold price over a period you choose, and see what the news said at the time.",
    goesIn: [
      "A history period, or your own start and end dates. Only prices inside that range are used.",
      "Optionally, separate percentages for spikes and falls. Empty uses the server default.",
      "Which trends to show (highest % difference, last or first) and how many of each, 1 to 25.",
    ],
    steps: [
      "Convert gold prices to rupees per gram and smooth them with a short rolling average.",
      "Mark the day each rise or fall turned. A trend runs from where it started to that peak or low.",
      "Search Google News for each trend period and score every headline with a small local model.",
      "If an AI model is available, write one overview from the trend periods and their top headlines.",
    ],
    comesOut: [
      "Spikes and falls on separate tabs, sortable by date or % difference.",
      "Up to 5 headlines for each, ordered by date, with confidence, publisher and link. A headline shows what was reported, not a proven cause.",
    ],
  },
  forecast: {
    purpose:
      "Look at where gold in rupees, gold in dollars and the exchange rate might head over the weeks ahead, with a range that shows how uncertain that is. It shows a possible direction, not a promise.",
    goesIn: [
      "How far ahead to look, in weeks.",
      "How detailed the forecast is: daily or weekly points.",
      "The retail charge, and optionally the AI model for the overview, in the header.",
    ],
    steps: [
      "Download the full price history for gold and the exchange rate.",
      "Train a statistical model on each series using its own recent changes and momentum.",
      "Project each series forward and widen an 80% range the further ahead it looks. Gold in rupees per gram is derived from the other two.",
      "Test the method on past data by repeatedly forecasting a period it has not seen, and record how far off it was.",
      "Only after the forecast is finished, check whether an AI model is available and, if so, have it summarize the finished numbers.",
    ],
    comesOut: [
      "An AI Overview of the forecast, when a model is available.",
      "Forecast cards and a chart with the 80% range for each price.",
      "Side-by-side paths, how the range widens, and expected change by the end and by each period.",
      "A table of every forecast point, and downloadable files.",
    ],
  },
  savings: {
    purpose:
      "Compare putting a one-time amount of gold against the same money in an interest-bearing savings account, from a past date to today.",
    goesIn: [
      "A start date in the past. Leave it empty for the oldest date with data.",
      "How many grams of gold you buy, and optionally a savings amount. Leave the amount empty to match the gold's cost.",
      "The savings interest rate and how often interest is added, and the retail charge and optionally the AI model in the header.",
    ],
    steps: [
      "Buy the gold on the start date, or the next trading day. In the Retail view the price includes the retail charge.",
      "Put the same money into savings and add interest at your rate up to today.",
      "Value the gold at today's original price, since that is roughly what a buyer-back pays.",
      "Compare growth, and try every other start date to see how much timing mattered.",
      "Only after the comparison is finished, check whether an AI model is available and, if so, have it summarize the finished numbers.",
    ],
    comesOut: [
      "An AI Overview of the comparison, when a model is available.",
      "The value of each side today, the gain, and the yearly rate.",
      "Charts for value over time, gold's lead, year-by-year change and falls from the peak.",
      "Statistics such as the interest rate savings needed to match gold, how rupee weakness added to gold's gain, and rolling holding periods.",
    ],
  },
  "savings-monthly": {
    purpose:
      "Compare investing the same amount in gold every month against paying it into a monthly recurring deposit (RD), from a past date to today.",
    goesIn: [
      "A start date in the past. Leave it empty for the oldest date with data.",
      "The amount invested each month, the RD interest rate and how often it compounds.",
      "When each month's gold is bought: the cheapest day from the 1st to the 10th, or the first trading day. The retail charge and optionally the AI model are in the header.",
    ],
    steps: [
      "Each month the RD receives the amount on the 1st and grows until today.",
      "Each month the same amount buys gold on the day your rule picks. In the Retail view the price includes the retail charge.",
      "Months whose buying window has not finished yet are left out for both sides, so both get identical installments.",
      "Add up all the gold bought, value it at today's original price, and compare it with the RD balance.",
      "Only after the comparison is finished, check whether an AI model is available and, if so, have it summarize the finished numbers.",
    ],
    comesOut: [
      "An AI Overview of the comparison, when a model is available.",
      "The value of each side today and the yearly return on the money paid in.",
      "Charts for value over time, gold's lead over the RD, and your average cost per gram against the market.",
      "Year-end snapshots, a table of every installment, and downloadable files.",
    ],
  },
};
