import { existsSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const appDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../app");

describe("classified Next.js route groups", () => {
  it("groups cashflow and category routes without changing URL segments", () => {
    for (const route of [
      "(cashflow)/cashflow/page.tsx",
      "(cashflow)/cashflow/transactions/page.tsx",
      "(cashflow)/cashflow/transactions/print/page.tsx",
      "(cashflow)/categories/page.tsx",
    ]) {
      expect(existsSync(path.join(appDir, route)), route).toBe(true);
    }
  });

  it("groups investment routes without changing URL segments", () => {
    for (const route of [
      "(investing)/investments/page.tsx",
      "(investing)/investments/discrepancies/page.tsx",
      "(investing)/investments/holdings/page.tsx",
      "(investing)/investments/transactions/page.tsx",
      "(investing)/investments/valuations/page.tsx",
    ]) {
      expect(existsSync(path.join(appDir, route)), route).toBe(true);
    }
  });
});
