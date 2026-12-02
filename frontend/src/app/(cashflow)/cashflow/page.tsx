"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";
import { money } from "@/lib/utils";
import { getMasterCurrency } from "@/lib/format";
import { PageHeader } from "@/components/PageHeader";
import { MetricCard } from "@/components/MetricCard";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Segmented } from "@/components/ui/tabs";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { SankeyChart, SankeyDataResponse } from "@/components/SankeyChart";
import { CashflowModal } from "@/components/CashflowModal";
import { getCashflowPresetRange, isValidCashflowDateRange, type CashflowPreset } from "@/lib/cashflowDateRanges";
import {
  CASHFLOW_RANGE_STORAGE_KEY,
  parseCashflowRangeSelection,
  serializeCashflowRangeSelection,
  type CashflowRangeSelection,
  type StandardCashflowTimeframe,
} from "@/lib/cashflowRangePreference";
import { ArrowRight, CalendarDays, Plus } from "lucide-react";

interface CashflowSummary {
  total_income: number;
  total_expenses: number;
  total_invested: number;
  net_savings: number;
  savings_rate_pct: number;
  breakdown_by_label?: Record<string, number>;
  top_expense_categories?: { category: string; amount: number; pct: number }[];
}

type TimeframeOption = StandardCashflowTimeframe | "custom";

const CUSTOM_PRESETS: { value: CashflowPreset; label: string }[] = [
  { value: "lastWeek", label: "Last Week" },
  { value: "lastMonth", label: "Last Month" },
  { value: "last30Days", label: "Last 30 days" },
  { value: "last6Months", label: "Last 6 months" },
  { value: "last5MonthsAndCurrent", label: "Last 5 months + current month" },
];

const DEFAULT_RANGE_SELECTION: CashflowRangeSelection = { type: "standard", timeframe: "month" };

function getSelectionDateRange(selection: CashflowRangeSelection): { start: string | null; end: string | null } {
  if (selection.type === "preset") return getCashflowPresetRange(selection.preset);
  if (selection.type === "manual") return selection.range;

  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  const today = `${year}-${month}-${day}`;

  if (selection.timeframe === "week") {
    const date = new Date(now);
    date.setDate(date.getDate() - 7);
    const start = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
    return { start, end: today };
  }
  if (selection.timeframe === "month") return { start: `${year}-${month}-01`, end: today };
  if (selection.timeframe === "ytd") return { start: `${year}-01-01`, end: today };
  return { start: null, end: null };
}

export default function CashflowOverviewPage() {
  const [summary, setSummary] = useState<CashflowSummary | null>(null);
  const [sankeyData, setSankeyData] = useState<SankeyDataResponse | null>(null);
  const [masterCurrency, setMasterCurrency] = useState<string>("EUR");
  const [rangeSelection, setRangeSelection] = useState<CashflowRangeSelection>(DEFAULT_RANGE_SELECTION);
  const [rangePreferenceLoaded, setRangePreferenceLoaded] = useState(false);
  const [draftStartDate, setDraftStartDate] = useState("");
  const [draftEndDate, setDraftEndDate] = useState("");
  const [isCustomRangeOpen, setIsCustomRangeOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [isRecordModalOpen, setIsRecordModalOpen] = useState(false);

  const timeframe: TimeframeOption = rangeSelection.type === "standard"
    ? rangeSelection.timeframe
    : "custom";

  useEffect(() => {
    let savedSelection: CashflowRangeSelection | null = null;
    try {
      savedSelection = parseCashflowRangeSelection(window.localStorage.getItem(CASHFLOW_RANGE_STORAGE_KEY));
    } catch {
      savedSelection = null;
    }
    setRangeSelection(savedSelection ?? DEFAULT_RANGE_SELECTION);
    setRangePreferenceLoaded(true);
  }, []);

  useEffect(() => {
    if (!rangePreferenceLoaded) return;
    try {
      window.localStorage.setItem(CASHFLOW_RANGE_STORAGE_KEY, serializeCashflowRangeSelection(rangeSelection));
    } catch {
      // Keep the dashboard usable when browser storage is unavailable.
    }
  }, [rangePreferenceLoaded, rangeSelection]);

  const handleCustomRangeOpenChange = (open: boolean) => {
    if (open) {
      const selectedRange = getSelectionDateRange(rangeSelection);
      const initialRange = selectedRange.start && selectedRange.end
        ? selectedRange
        : getCashflowPresetRange("last30Days");
      setDraftStartDate(initialRange.start ?? "");
      setDraftEndDate(initialRange.end ?? "");
    }
    setIsCustomRangeOpen(open);
  };

  const applyCustomPreset = (preset: CashflowPreset) => {
    setRangeSelection({ type: "preset", preset });
    setIsCustomRangeOpen(false);
  };

  const applyManualRange = () => {
    if (!isValidCashflowDateRange(draftStartDate, draftEndDate)) return;
    setRangeSelection({ type: "manual", range: { start: draftStartDate, end: draftEndDate } });
    setIsCustomRangeOpen(false);
  };

  const hasValidCustomRange = isValidCashflowDateRange(draftStartDate, draftEndDate);

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      let activeCurrency = "EUR";
      try {
        const settingsRes = await apiFetch<{ master_currency: string }>("/settings");
        if (settingsRes?.master_currency) {
          activeCurrency = settingsRes.master_currency.trim().toUpperCase();
        }
      } catch {
        activeCurrency = getMasterCurrency();
      }
      setMasterCurrency(activeCurrency);

      const { start, end } = getSelectionDateRange(rangeSelection);
      const queryParams = new URLSearchParams();
      if (start) queryParams.append("start_date", start);
      if (end) queryParams.append("end_date", end);
      queryParams.append("include_investments", "true");
      queryParams.append("master_currency", activeCurrency);

      const qs = queryParams.toString() ? `?${queryParams.toString()}` : "";
      const sankeyQs = `?depth=2&include_investments=true&master_currency=${activeCurrency}${start ? `&start_date=${start}` : ""}${end ? `&end_date=${end}` : ""}`;

      const [sumRes, sankeyRes] = await Promise.all([
        apiFetch<CashflowSummary>(`/cashflow/summary${qs}`),
        apiFetch<SankeyDataResponse>(`/cashflow/sankey${sankeyQs}`).catch(() => null),
      ]);

      setSummary(sumRes);
      setSankeyData(sankeyRes);
    } catch (err) {
      console.error("Failed to load cashflow data:", err);
    } finally {
      setLoading(false);
    }
  }, [rangeSelection]);

  useEffect(() => {
    document.title = "Income & Spend · greenline";
    if (!rangePreferenceLoaded) return;
    loadData();
  }, [loadData, rangePreferenceLoaded]);

  const totalInflow = summary?.total_income ?? 0;
  const totalSpends = summary?.total_expenses ?? 0;
  const netSavings = summary?.net_savings ?? 0;
  const savingsRate = summary?.savings_rate_pct ?? (totalInflow > 0 ? Math.round(((totalInflow - totalSpends) / totalInflow) * 100) : 0);

  const breakdown = summary?.breakdown_by_label || {};
  const essentialSpend = breakdown["ESSENTIAL"] ?? 0;
  const discretionarySpend = breakdown["DISCRETIONARY"] ?? 0;
  const luxurySpend = breakdown["LUXURY"] ?? 0;

  return (
    <>
      <PageHeader
        title="Income & spend"
        description="Where money came from and where it went this period."
        actions={
          <div className="flex flex-wrap items-center justify-end gap-3">
            <Segmented
              size="sm"
              value={timeframe}
              onChange={(v) => setRangeSelection({ type: "standard", timeframe: v as StandardCashflowTimeframe })}
              options={[
                { value: "week", label: "Week" },
                { value: "month", label: "Month" },
                { value: "ytd", label: "YTD" },
                { value: "all", label: "All" },
              ]}
            />
            <Popover open={isCustomRangeOpen} onOpenChange={handleCustomRangeOpenChange}>
              <PopoverTrigger
                render={
                  <Button
                    type="button"
                    variant={timeframe === "custom" ? "default" : "outline"}
                    size="xs"
                    aria-label="Custom date range"
                  >
                    <CalendarDays aria-hidden="true" />
                    Custom
                  </Button>
                }
              />
              <PopoverContent
                align="end"
                className="w-[min(20rem,calc(100vw-2rem))] gap-3 rounded-card border border-border bg-surface-2 p-4 text-foreground shadow-card ring-0"
                style={{ backgroundColor: "var(--surface-2)" }}
              >
                <div>
                  <h2 className="text-sm font-semibold text-foreground">Custom date range</h2>
                  <p className="mt-1 text-xs text-muted">Choose a quick range or enter dates.</p>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  {CUSTOM_PRESETS.map((preset) => (
                    <Button
                      key={preset.value}
                      type="button"
                      size="xs"
                      variant="outline"
                      className="h-auto min-h-8 justify-start rounded-control border-border bg-surface text-left normal-case tracking-normal hover:bg-background last:col-span-2"
                      onClick={() => applyCustomPreset(preset.value)}
                    >
                      {preset.label}
                    </Button>
                  ))}
                </div>

                <div className="grid grid-cols-2 gap-3 border-t border-border pt-3">
                  <label className="grid gap-1.5 text-xs font-medium text-muted">
                    Start date
                    <input
                      aria-label="Start date"
                      type="date"
                      value={draftStartDate}
                      onChange={(event) => setDraftStartDate(event.target.value)}
                      className="scheme-light dark:scheme-dark h-9 min-w-0 rounded-control border border-border bg-surface px-2 text-sm text-foreground outline-none focus-visible:ring-2 focus-visible:ring-ring"
                    />
                  </label>
                  <label className="grid gap-1.5 text-xs font-medium text-muted">
                    End date
                    <input
                      aria-label="End date"
                      type="date"
                      value={draftEndDate}
                      onChange={(event) => setDraftEndDate(event.target.value)}
                      className="scheme-light dark:scheme-dark h-9 min-w-0 rounded-control border border-border bg-surface px-2 text-sm text-foreground outline-none focus-visible:ring-2 focus-visible:ring-ring"
                    />
                  </label>
                </div>
                {draftStartDate && draftEndDate && draftStartDate > draftEndDate && (
                  <p role="alert" className="text-xs text-destructive">End date must be on or after the start date.</p>
                )}
                <Button
                  type="button"
                  size="sm"
                  className="w-full"
                  disabled={!hasValidCustomRange}
                  onClick={applyManualRange}
                  aria-label="Apply custom range"
                >
                  Apply range
                </Button>
              </PopoverContent>
            </Popover>
            <Button size="sm" onClick={() => setIsRecordModalOpen(true)}>
              <Plus className="size-4" />
              <span>Record</span>
            </Button>
          </div>
        }
      />

      {/* Three Financial Pulse Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <MetricCard
          label="Total inflow"
          value={totalInflow}
          currency={masterCurrency}
          tone="gain"
          hint="Salary, consulting, dividends"
        />
        <Card className="rounded-card border border-border bg-surface p-3 shadow-card">
          <div className="flex items-baseline justify-between gap-3">
            <span className="eyebrow">Total spends</span>
            <span className="text-heading font-semibold tnum text-loss">{money(totalSpends, masterCurrency)}</span>
          </div>
          <div className="mt-2.5 border-t border-border pt-2">
            <div className="text-[10px] uppercase tracking-wider text-subtle font-medium">Classification</div>
            <dl data-testid="cashflow-spend-breakdown" className="mt-1.5 grid grid-cols-3 gap-2 text-[11px]">
              <div className="min-w-0">
                <dt className="truncate text-gain">Essential</dt>
                <dd className="mt-0.5 truncate font-semibold text-foreground tabular-nums">{money(essentialSpend, masterCurrency)}</dd>
              </div>
              <div className="min-w-0">
                <dt className="truncate text-warn">Discretionary</dt>
                <dd className="mt-0.5 truncate font-semibold text-foreground tabular-nums">{money(discretionarySpend, masterCurrency)}</dd>
              </div>
              <div className="min-w-0">
                <dt className="truncate text-muted">Luxury</dt>
                <dd className="mt-0.5 truncate font-semibold text-foreground tabular-nums">{money(luxurySpend, masterCurrency)}</dd>
              </div>
            </dl>
          </div>
        </Card>
        <MetricCard
          label="Net retained"
          value={netSavings}
          currency={masterCurrency}
          tone={netSavings >= 0 ? "gain" : "loss"}
          hint={`Savings rate ${savingsRate}%`}
        />
      </div>

      {/* Cashflow Diagram: Sankey Flow Chart */}
      <Card className="mt-6 overflow-hidden border border-border bg-surface shadow-card">
        <CardHeader className="flex flex-row items-center justify-between gap-4">
          <div>
            <CardTitle>Cashflow diagram</CardTitle>
            <CardDescription>Follow income through spending, investments, and retained cash</CardDescription>
          </div>
          <Link
            href="/cashflow/transactions"
            className="flex items-center gap-1.5 text-label font-medium text-primary hover:underline"
          >
            <span>View all transactions</span>
            <ArrowRight className="size-3.5" />
          </Link>
        </CardHeader>
        <CardContent>
          {sankeyData && sankeyData.nodes && sankeyData.nodes.length > 0 ? (
            <SankeyChart
              data={sankeyData}
              loading={loading}
              currency={masterCurrency}
            />
          ) : (
            <div className="py-16 text-center text-label text-muted">
              {loading ? "Calculating cashflow movements..." : "No cash movements recorded for this period."}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Cashflow Record Modal */}
      {isRecordModalOpen && (
        <CashflowModal
          isOpen={isRecordModalOpen}
          initialData={null}
          onClose={() => setIsRecordModalOpen(false)}
          onSuccess={() => {
            setIsRecordModalOpen(false);
            loadData();
          }}
        />
      )}
    </>
  );
}
