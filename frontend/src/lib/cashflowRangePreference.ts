import { isValidCashflowDateRange, type CashflowDateRange, type CashflowPreset } from "@/lib/cashflowDateRanges";

export const CASHFLOW_RANGE_STORAGE_KEY = "greenline_cashflow_range_selection";

export type StandardCashflowTimeframe = "week" | "month" | "ytd" | "all";

export type CashflowRangeSelection =
  | { type: "standard"; timeframe: StandardCashflowTimeframe }
  | { type: "preset"; preset: CashflowPreset }
  | { type: "manual"; range: CashflowDateRange };

const STANDARD_TIMEFRAMES = new Set<StandardCashflowTimeframe>(["week", "month", "ytd", "all"]);
const CUSTOM_PRESETS = new Set<CashflowPreset>([
  "lastWeek",
  "lastMonth",
  "last30Days",
  "last6Months",
  "last5MonthsAndCurrent",
]);

export function serializeCashflowRangeSelection(selection: CashflowRangeSelection): string {
  return JSON.stringify(selection);
}

export function parseCashflowRangeSelection(value: string | null): CashflowRangeSelection | null {
  if (!value) return null;

  try {
    const parsed: unknown = JSON.parse(value);
    if (!parsed || typeof parsed !== "object") return null;

    const selection = parsed as Record<string, unknown>;
    if (
      selection.type === "standard" &&
      typeof selection.timeframe === "string" &&
      STANDARD_TIMEFRAMES.has(selection.timeframe as StandardCashflowTimeframe)
    ) {
      return { type: "standard", timeframe: selection.timeframe as StandardCashflowTimeframe };
    }

    if (
      selection.type === "preset" &&
      typeof selection.preset === "string" &&
      CUSTOM_PRESETS.has(selection.preset as CashflowPreset)
    ) {
      return { type: "preset", preset: selection.preset as CashflowPreset };
    }

    if (selection.type === "manual" && selection.range && typeof selection.range === "object") {
      const range = selection.range as Record<string, unknown>;
      if (
        typeof range.start === "string" &&
        typeof range.end === "string" &&
        isValidCashflowDateRange(range.start, range.end)
      ) {
        return { type: "manual", range: { start: range.start, end: range.end } };
      }
    }
  } catch {
    return null;
  }

  return null;
}
