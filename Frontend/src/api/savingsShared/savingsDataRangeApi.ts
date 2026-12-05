import { isRecord, requireThat } from "../apiGuards";
import { API_ROUTES } from "../apiRoutes";
import { requestJson } from "../httpClient";
import type { SavingsDataRange } from "../../types/savingsShared/savingsSharedTypes";

function parseDataRange(payload: unknown): SavingsDataRange {
  requireThat(
    isRecord(payload) &&
      typeof payload.earliest_date === "string" &&
      typeof payload.latest_date === "string",
    "The server response did not contain the available date range."
  );
  return payload as unknown as SavingsDataRange;
}

/** Both savings tabs use the same market data, so they share this lookup. */
export function fetchSavingsDataRange(signal: AbortSignal): Promise<SavingsDataRange> {
  return requestJson(API_ROUTES.savingsDataRange, { signal, parseResult: parseDataRange });
}
