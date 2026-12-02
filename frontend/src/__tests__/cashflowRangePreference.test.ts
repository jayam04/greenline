import { describe, expect, it } from "vitest";
import {
  parseCashflowRangeSelection,
  serializeCashflowRangeSelection,
  type CashflowRangeSelection,
} from "@/lib/cashflowRangePreference";

describe("Cashflow range preference persistence", () => {
  it("round-trips standard, quick preset, and exact manual date selections", () => {
    const selections: CashflowRangeSelection[] = [
      { type: "standard", timeframe: "ytd" },
      { type: "preset", preset: "lastMonth" },
      { type: "manual", range: { start: "2026-02-01", end: "2026-02-28" } },
    ];

    for (const selection of selections) {
      expect(parseCashflowRangeSelection(serializeCashflowRangeSelection(selection))).toEqual(selection);
    }
  });

  it("rejects malformed or invalid stored selections", () => {
    expect(parseCashflowRangeSelection("not json")).toBeNull();
    expect(parseCashflowRangeSelection(JSON.stringify({ type: "preset", preset: "unknown" }))).toBeNull();
    expect(parseCashflowRangeSelection(JSON.stringify({
      type: "manual",
      range: { start: "2026-03-02", end: "2026-03-01" },
    }))).toBeNull();
  });
});
