import { describe, expect, it } from "vitest";
import { getCashflowPresetRange, isValidCashflowDateRange } from "@/lib/cashflowDateRanges";

describe("Cashflow date range presets", () => {
  it("uses the previous complete Monday-to-Sunday week", () => {
    expect(getCashflowPresetRange("lastWeek", new Date(2026, 11, 2))).toEqual({
      start: "2026-11-23",
      end: "2026-11-29",
    });
  });

  it("uses the previous complete calendar month across a year boundary", () => {
    expect(getCashflowPresetRange("lastMonth", new Date(2026, 0, 5))).toEqual({
      start: "2025-12-01",
      end: "2025-12-31",
    });
  });

  it("includes today in a 30-day range", () => {
    expect(getCashflowPresetRange("last30Days", new Date(2026, 2, 1))).toEqual({
      start: "2026-01-31",
      end: "2026-03-01",
    });
  });

  it("clamps the six-month start to the last day of a shorter month", () => {
    expect(getCashflowPresetRange("last6Months", new Date(2024, 7, 31))).toEqual({
      start: "2024-02-29",
      end: "2024-08-31",
    });
  });

  it("starts five months before the current month for the six-month calendar range", () => {
    expect(getCashflowPresetRange("last5MonthsAndCurrent", new Date(2026, 11, 2))).toEqual({
      start: "2026-07-01",
      end: "2026-12-02",
    });
  });

  it("validates complete, ordered manual ranges", () => {
    expect(isValidCashflowDateRange("2026-01-01", "2026-01-01")).toBe(true);
    expect(isValidCashflowDateRange("2026-01-02", "2026-01-01")).toBe(false);
    expect(isValidCashflowDateRange("", "2026-01-01")).toBe(false);
    expect(isValidCashflowDateRange("2026-01-01", "")).toBe(false);
  });
});
