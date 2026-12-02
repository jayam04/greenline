"use client";

import React, { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { formatQty, formatNum, formatCleanMoney, formatXirr, convertCurrencyToEUR, convertCurrency } from "@/lib/format";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import {
  ChevronDown, ChevronRight, Layers, ArrowUpRight, ArrowDownRight,
  Plus, ArrowUpDown, ArrowUp, ArrowDown, CheckCircle2
} from "lucide-react";
import { TransactionModal } from "@/components/TransactionModal";

interface Lot {
  lot_id: number;
  buy_date: string;
  quantity_original: number;
  quantity_remaining: number;
  cost_per_unit: number;
}

interface Holding {
  asset_id: number;
  symbol: string;
  name: string;
  asset_type: string;
  sector: string;
  currency: string;
  quantity_held: number;
  avg_cost_price: number;
  total_cost: number;
  latest_price: number;
  latest_price_date: string;
  previous_price?: number;
  change_1d?: number;
  change_1d_pct?: number;
  value_change_1d?: number;
  current_value: number;
  unrealized_pnl: number;
  unrealized_pnl_pct: number;
  realized_pnl: number;
  realized_pnl_pct: number;
  dividend_income?: number;
  capital_gains_realized?: number;
  fees_and_taxes?: number;
  total_fees?: number;
  total_taxes?: number;
  net_pnl?: number;
  net_pnl_pct?: number;
  xirr: number | null;
  open_lots: Lot[];
}

interface PortfolioSummary {
  total_net_worth: number;
  total_invested: number;
  total_current_value: number;
  cash_balance: number;
  total_realized_pnl: number;
  total_unrealized_pnl: number;
  total_dividend_income?: number;
  total_capital_gains_realized?: number;
  total_value_change_1d?: number;
  total_change_1d_pct?: number;
  total_fees?: number;
  total_taxes?: number;
  portfolio_xirr: number | null;
  top_holdings: Holding[];
  closed_holdings?: Holding[];
}

type SortField =
  | "current_value"
  | "unrealized_pnl"
  | "realized_pnl"
  | "net_pnl"
  | "xirr"
  | "symbol"
  | "total_cost"
  | "quantity_held"
  | "value_change_1d";

export default function HoldingsPage() {
  const [holdings, setHoldings] = useState<Holding[]>([]);
  const [closedHoldings, setClosedHoldings] = useState<Holding[]>([]);
  const [summary, setSummary] = useState<PortfolioSummary | null>(null);
  const [masterCurrency, setMasterCurrency] = useState<string>("EUR");
  const [loading, setLoading] = useState(true);
  const [expandedRow, setExpandedRow] = useState<number | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  // Sorting state
  const [sortField, setSortField] = useState<SortField>("current_value");
  const [sortDirection, setSortDirection] = useState<"asc" | "desc">("desc");

  useEffect(() => {
    document.title = "Holdings · greenline";
    loadData();
    apiFetch<{ master_currency: string }>("/settings")
      .then((res) => {
        if (res?.master_currency) {
          setMasterCurrency(res.master_currency.trim().toUpperCase());
        }
      })
      .catch(() => {
        const local = (typeof window !== "undefined" && localStorage.getItem("greenline_master_currency")) || "EUR";
        setMasterCurrency(local);
      });
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const sumData = await apiFetch<PortfolioSummary>("/portfolio/summary");
      setSummary(sumData);
      setHoldings(sumData?.top_holdings || []);
      setClosedHoldings(sumData?.closed_holdings || []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const toggleRow = (assetId: number) => {
    setExpandedRow(expandedRow === assetId ? null : assetId);
  };

  const handleSort = (field: SortField) => {
    if (sortField === field) {
      setSortDirection(sortDirection === "asc" ? "desc" : "asc");
    } else {
      setSortField(field);
      setSortDirection("desc");
    }
  };

  // Convert all holdings & metrics to active master currency for the top 6 KPI cards
  const totalValueEUR = holdings.reduce(
    (acc, h) => acc + convertCurrency(h.current_value, h.currency, masterCurrency),
    0
  );
  const totalCostEUR = holdings.reduce(
    (acc, h) => acc + convertCurrency(h.total_cost, h.currency, masterCurrency),
    0
  );
  const totalUnrealizedEUR = totalValueEUR - totalCostEUR;
  const totalRealizedEUR =
    holdings.reduce(
      (acc, h) => acc + convertCurrency(h.realized_pnl, h.currency, masterCurrency),
      0
    ) +
    closedHoldings.reduce(
      (acc, h) => acc + convertCurrency(h.realized_pnl, h.currency, masterCurrency),
      0
    );

  const totalFeesAndTaxesEUR = (summary?.total_fees || 0) + (summary?.total_taxes || 0);
  const totalFeesAndTaxesMaster = convertCurrency(totalFeesAndTaxesEUR, "EUR", masterCurrency);
  const totalNetPnLEUR = (totalRealizedEUR + totalUnrealizedEUR) - totalFeesAndTaxesMaster;

  // Sorted holdings
  const sortedHoldings = [...holdings].sort((a, b) => {
    let comparison = 0;
    switch (sortField) {
      case "symbol":
        comparison = (a.name || a.symbol).localeCompare(b.name || b.symbol);
        break;
      case "quantity_held":
        comparison = a.quantity_held - b.quantity_held;
        break;
      case "total_cost":
        comparison = a.total_cost - b.total_cost;
        break;
      case "current_value":
        comparison = a.current_value - b.current_value;
        break;
      case "value_change_1d":
        comparison = (a.value_change_1d || 0) - (b.value_change_1d || 0);
        break;
      case "unrealized_pnl":
        comparison = a.unrealized_pnl - b.unrealized_pnl;
        break;
      case "realized_pnl":
        comparison = a.realized_pnl - b.realized_pnl;
        break;
      case "net_pnl": {
        const netA = a.net_pnl !== undefined ? a.net_pnl : (a.realized_pnl + a.unrealized_pnl);
        const netB = b.net_pnl !== undefined ? b.net_pnl : (b.realized_pnl + b.unrealized_pnl);
        comparison = netA - netB;
        break;
      }
      case "xirr": {
        const valA = a.xirr !== null && a.xirr !== undefined ? a.xirr : -999999;
        const valB = b.xirr !== null && b.xirr !== undefined ? b.xirr : -999999;
        comparison = valA - valB;
        break;
      }
      default:
        comparison = 0;
    }
    return sortDirection === "desc" ? -comparison : comparison;
  });

  const renderSortIcon = (field: SortField) => {
    if (sortField !== field) {
      return <ArrowUpDown className="w-3 h-3 text-slate-300 opacity-60 group-hover:opacity-100" />;
    }
    return sortDirection === "asc" ? (
      <ArrowUp className="w-3 h-3 text-blue-600" />
    ) : (
      <ArrowDown className="w-3 h-3 text-blue-600" />
    );
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Positions & Holdings"
        description="Active asset positions, FIFO cost lots, current valuations, and annualized return metrics"
        actions={
          <Button size="sm" onClick={() => setIsModalOpen(true)}>
            <Plus className="size-4" />
            <span>Add transaction</span>
          </Button>
        }
      />

      {/* 7 Summary KPI Cards (Converted to Master Currency, Dynamic for 1D / All-Time) */}
      <div data-testid="holdings-kpi-grid" className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-7 gap-3.5">
        {/* Card 1: Total Positions Value */}
        <div className="getquin-card rounded-card border border-border bg-surface p-3.5 shadow-card">
          <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-wider text-muted">
            <span>Positions Value</span>
          </div>
          <div className="text-xl font-extrabold text-foreground tabular-nums mt-1 truncate">
            {formatCleanMoney(totalValueEUR, masterCurrency)}
          </div>
        </div>

        {/* Card 2: Invested Cost */}
        <div className="getquin-card rounded-card border border-border bg-surface p-3.5 shadow-card">
          <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-wider text-muted">
            <span>Invested Cost</span>
          </div>
          <div className="text-xl font-extrabold text-foreground tabular-nums mt-1 truncate">
            {formatCleanMoney(totalCostEUR, masterCurrency)}
          </div>
        </div>

        {/* Card 3: Total Unrealized P&L */}
        <div className="getquin-card rounded-card border border-border bg-surface p-3.5 shadow-card">
          <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-wider text-muted">
            <span>Unrealized P&amp;L</span>
          </div>
          <div className={`text-xl font-extrabold tabular-nums mt-1 flex items-center gap-1 truncate ${totalUnrealizedEUR >= 0 ? "text-gain" : "text-loss"}`}>
            {totalUnrealizedEUR >= 0 ? <ArrowUpRight className="w-4 h-4 shrink-0" /> : <ArrowDownRight className="w-4 h-4 shrink-0" />}
            <span className="truncate">{formatCleanMoney(totalUnrealizedEUR, masterCurrency)}</span>
          </div>
        </div>

        {/* Card 4: Total Realized P&L */}
        <div className="getquin-card rounded-card border border-border bg-surface p-3.5 shadow-card">
          <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-wider text-muted">
            <span>Realized P&L</span>
          </div>
          <div className={`text-xl font-extrabold tabular-nums mt-1 flex items-center gap-1 truncate ${totalRealizedEUR >= 0 ? "text-gain" : "text-loss"}`}>
            {totalRealizedEUR >= 0 ? <ArrowUpRight className="w-4 h-4 shrink-0" /> : <ArrowDownRight className="w-4 h-4 shrink-0" />}
            <span className="truncate">{formatCleanMoney(totalRealizedEUR, masterCurrency)}</span>
          </div>
        </div>

        {/* Card 5: Fees & Taxes */}
        <div className="getquin-card rounded-card border border-border bg-surface p-3.5 shadow-card">
          <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-wider text-muted">
            <span>Fees & Taxes</span>
          </div>
          <div className="text-xl font-extrabold text-muted tabular-nums mt-1 truncate">
            {formatCleanMoney(totalFeesAndTaxesMaster, masterCurrency)}
          </div>
        </div>

        {/* Card 6: Total Net P&L */}
        <div className="getquin-card rounded-card border border-border bg-surface p-3.5 shadow-card">
          <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-wider text-muted">
            <span>Total Net P&L</span>
          </div>
          <div className={`text-xl font-extrabold tabular-nums mt-1 flex items-center gap-1 truncate ${totalNetPnLEUR >= 0 ? "text-gain" : "text-loss"}`}>
            {totalNetPnLEUR >= 0 ? <ArrowUpRight className="w-4 h-4 shrink-0" /> : <ArrowDownRight className="w-4 h-4 shrink-0" />}
            <span className="truncate">{formatCleanMoney(totalNetPnLEUR, masterCurrency)}</span>
          </div>
        </div>

        {/* Card 7: Net Portfolio XIRR */}
        <div className="getquin-card rounded-card border border-border bg-surface p-3.5 shadow-card" data-testid="kpi-portfolio-xirr">
          <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-wider text-muted">
            <span>Net Portfolio XIRR</span>
          </div>
          {summary?.portfolio_xirr !== null && summary?.portfolio_xirr !== undefined && !isNaN(summary.portfolio_xirr) && isFinite(summary.portfolio_xirr) ? (
            <div className={`text-xl font-extrabold tabular-nums mt-1 flex items-center gap-1 truncate ${summary.portfolio_xirr >= 0 ? "text-gain" : "text-loss"}`}>
              {summary.portfolio_xirr >= 0 ? <ArrowUpRight className="w-4 h-4 shrink-0" /> : <ArrowDownRight className="w-4 h-4 shrink-0" />}
              <span className="truncate">{formatXirr(summary.portfolio_xirr)}</span>
            </div>
          ) : (
            <div className="text-xl font-extrabold text-muted tabular-nums mt-1 truncate">
              -
            </div>
          )}
        </div>
      </div>

      {/* Active Holdings Table Card */}
      <div className="getquin-card rounded-card border border-border bg-surface p-5 shadow-card">
          <div className="flex items-center justify-between pb-3 mb-2 border-b border-border">
          <div className="flex items-center gap-3">
            <h3 className="text-body font-semibold text-foreground">Active Holdings</h3>
            <span className="eyebrow">Open positions</span>
          </div>
          <span className="text-[10px] font-bold text-muted">{sortedHoldings.length} Positions</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="text-[11px] font-bold text-muted border-b border-border dark:border-slate-800">
                <th className="py-2.5 px-2 w-8"></th>

                {/* Asset Column */}
                <th
                  onClick={() => handleSort("symbol")}
                  className="py-2.5 px-3 cursor-pointer select-none hover:text-foreground transition-colors group"
                >
                  <div className="flex items-center gap-1">
                    <span>Asset</span>
                    {renderSortIcon("symbol")}
                  </div>
                </th>

                {/* Quantity Column */}
                <th
                  onClick={() => handleSort("quantity_held")}
                  className="py-2.5 px-3 text-right cursor-pointer select-none hover:text-foreground transition-colors group"
                >
                  <div className="flex items-center justify-end gap-1">
                    <span>Quantity</span>
                    {renderSortIcon("quantity_held")}
                  </div>
                </th>

                {/* Total Cost Column (Merged with Avg Cost) */}
                <th
                  onClick={() => handleSort("total_cost")}
                  className="py-2.5 px-3 text-right cursor-pointer select-none hover:text-foreground transition-colors group"
                >
                  <div className="flex items-center justify-end gap-1">
                    <span>Total Cost</span>
                    {renderSortIcon("total_cost")}
                  </div>
                </th>

                {/* Current Value Column (Merged with Current Price) */}
                <th
                  onClick={() => handleSort("current_value")}
                  className="py-2.5 px-3 text-right cursor-pointer select-none hover:text-foreground transition-colors group"
                >
                  <div className="flex items-center justify-end gap-1">
                    <span>Current Value</span>
                    {renderSortIcon("current_value")}
                  </div>
                </th>

                {/* All-time unrealized P&L */}
                <th
                  onClick={() => handleSort("unrealized_pnl")}
                  className="py-2.5 px-3 text-right cursor-pointer select-none hover:text-foreground transition-colors group"
                >
                  <div className="flex items-center justify-end gap-1">
                    <span>Unrealized P&amp;L</span>
                    {renderSortIcon("unrealized_pnl")}
                  </div>
                </th>

                <th onClick={() => handleSort("value_change_1d")} className="py-2.5 px-3 text-right cursor-pointer select-none hover:text-foreground transition-colors group">
                  <div className="flex items-center justify-end gap-1">
                    <span>Last Day Change</span>
                    {renderSortIcon("value_change_1d")}
                  </div>
                </th>

                {/* Realized P&L Column */}
                <th
                  onClick={() => handleSort("realized_pnl")}
                  className="py-2.5 px-3 text-right cursor-pointer select-none hover:text-foreground transition-colors group"
                >
                  <div className="flex items-center justify-end gap-1">
                    <span>Realized P&L</span>
                    {renderSortIcon("realized_pnl")}
                  </div>
                </th>

                {/* Net P&L Column (NEW) */}
                <th
                  onClick={() => handleSort("net_pnl")}
                  className="py-2.5 px-3 text-right cursor-pointer select-none hover:text-foreground transition-colors group"
                >
                  <div className="flex items-center justify-end gap-1">
                    <span>Net P&L</span>
                    {renderSortIcon("net_pnl")}
                  </div>
                </th>

                {/* XIRR Column */}
                <th
                  onClick={() => handleSort("xirr")}
                  className="py-2.5 px-3 text-right cursor-pointer select-none hover:text-foreground transition-colors group"
                >
                  <div className="flex items-center justify-end gap-1">
                    <span>XIRR</span>
                    {renderSortIcon("xirr")}
                  </div>
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border tabular-nums">
              {sortedHoldings.length > 0 ? (
                sortedHoldings.map((h) => {
                  const isExpanded = expandedRow === h.asset_id;
                  const initials = h.symbol.replace(/[^a-zA-Z]/g, "").slice(0, 3).toUpperCase();
                  const isPositiveUnrealized = h.unrealized_pnl >= 0;
                  const isPositiveRealized = h.realized_pnl >= 0;
                  const hasRealized = Math.abs(h.realized_pnl) > 0.0001;
                  const hasXirr = h.xirr !== null && h.xirr !== undefined && !isNaN(h.xirr) && isFinite(h.xirr);
                  const isPositiveXirr = hasXirr && h.xirr! >= 0;
                  const netVal = h.net_pnl !== undefined ? h.net_pnl : (h.realized_pnl + h.unrealized_pnl);
                  const isPositiveNet = netVal >= 0;
                  const netPct = h.net_pnl_pct !== undefined ? h.net_pnl_pct : (h.total_cost > 0 ? (netVal / h.total_cost) * 100 : 0);

                  return (
                    <React.Fragment key={h.asset_id}>
                      <tr
                        onClick={() => toggleRow(h.asset_id)}
                        className="hover:bg-surface-2/80 cursor-pointer transition-colors"
                      >
                        <td className="py-3 px-2 text-muted">
                          {isExpanded ? (
                            <ChevronDown className="w-4 h-4 text-blue-600" />
                          ) : (
                            <ChevronRight className="w-4 h-4 text-slate-300" />
                          )}
                        </td>
                        <td className="py-3 px-3">
                          <div className="flex items-center gap-2.5">
                            <div className="w-7 h-7 rounded-lg bg-surface-2 text-foreground font-extrabold text-[10px] flex items-center justify-center border border-border/80 shrink-0">
                              {initials}
                            </div>
                            <div>
                              <div className="font-bold text-[#0F172A] text-xs">{h.name || h.symbol}</div>
                              <div className="text-[11px] font-semibold text-muted">{h.symbol}</div>
                            </div>
                          </div>
                        </td>
                        <td className="py-3 px-3 text-right font-bold">{formatQty(h.quantity_held)}</td>

                        {/* Merged Total Cost Column (Main: Total Cost, Sub: Avg Cost) */}
                        <td className="py-3 px-3 text-right">
                          <div className="font-semibold text-foreground">{formatCleanMoney(h.total_cost, h.currency)}</div>
                          <div className="text-[11px] font-medium text-muted mt-0.5">{formatCleanMoney(h.avg_cost_price, h.currency)}/u</div>
                        </td>

                        {/* Merged Current Value Column (Main: Current Value, Sub: Current Price) */}
                        <td className="py-3 px-3 text-right">
                          <div className="font-extrabold text-[#0F172A]">{formatCleanMoney(h.current_value, h.currency)}</div>
                          <div className="text-[11px] font-medium text-muted mt-0.5">{formatCleanMoney(h.latest_price, h.currency)}</div>
                        </td>

                        {/* 2-Line Unrealized P&L OR 1D Change */}
                        <td className="py-3 px-3 text-right">
                          <div className={`font-bold text-xs ${isPositiveUnrealized ? "text-gain" : "text-loss"}`}>
                            {formatCleanMoney(h.unrealized_pnl, h.currency)}
                          </div>
                          <div className={`text-[11px] font-semibold flex items-center justify-end gap-0.5 mt-0.5 ${isPositiveUnrealized ? "text-gain" : "text-loss"}`}>
                            {isPositiveUnrealized ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                            <span>{formatNum(Math.abs(h.unrealized_pnl_pct), 2)}%</span>
                          </div>
                        </td>

                        <td className="py-3 px-3 text-right">
                          {h.value_change_1d !== undefined && h.value_change_1d !== null ? (() => {
                            const change = h.value_change_1d!;
                            const previousValue = h.current_value - change;
                            const changePct = previousValue > 0 ? (change / previousValue) * 100 : null;
                            const positive = change >= 0;
                            return (
                              <>
                                <div className={`font-bold text-xs ${positive ? "text-gain" : "text-loss"}`}>
                                  {change > 0 ? "+" : change < 0 ? "-" : ""}{formatCleanMoney(change, h.currency)}
                                </div>
                                {changePct !== null ? (
                                  <div className={`text-[11px] font-semibold mt-0.5 ${positive ? "text-gain" : "text-loss"}`}>
                                    {changePct > 0 ? "+" : ""}{formatNum(changePct, 2)}%
                                  </div>
                                ) : <span className="text-[11px] text-muted">—</span>}
                              </>
                            );
                          })() : <span className="text-muted">—</span>}
                        </td>

                        {/* 2-Line Realized P&L: Line 1 Amount, Line 2 % with Arrow */}
                        <td className="py-3 px-3 text-right">
                          <div className={`font-bold text-xs ${isPositiveRealized ? "text-[#16A34A]" : "text-[#DC2626]"}`}>
                            {formatCleanMoney(h.realized_pnl, h.currency)}
                          </div>
                          {hasRealized ? (
                            <div className={`text-[11px] font-semibold flex items-center justify-end gap-0.5 mt-0.5 ${isPositiveRealized ? "text-[#16A34A]" : "text-[#DC2626]"}`}>
                              {isPositiveRealized ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                              <span>{formatNum(Math.abs(h.realized_pnl_pct || 0), 2)}%</span>
                            </div>
                          ) : (
                            <div className="text-[11px] font-medium text-muted mt-0.5">-</div>
                          )}
                        </td>

                        {/* Net P&L Column (NEW) */}
                        <td className="py-3 px-3 text-right">
                          <div className={`font-bold text-xs ${isPositiveNet ? "text-[#16A34A]" : "text-[#DC2626]"}`}>
                            {formatCleanMoney(netVal, h.currency)}
                          </div>
                          <div className={`text-[11px] font-semibold flex items-center justify-end gap-0.5 mt-0.5 ${isPositiveNet ? "text-[#16A34A]" : "text-[#DC2626]"}`}>
                            {isPositiveNet ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                            <span>{formatNum(Math.abs(netPct), 2)}%</span>
                          </div>
                        </td>

                        {/* XIRR Column with Sign-free Arrow */}
                        <td className="py-3 px-3 text-right" data-testid="holding-xirr-cell">
                          {hasXirr ? (
                            isPositiveXirr ? (
                              <span className="font-extrabold text-[#16A34A] flex items-center justify-end gap-0.5">
                                <ArrowUpRight className="w-3 h-3" />
                                {formatXirr(h.xirr)}
                              </span>
                            ) : (
                              <span className="font-extrabold text-[#DC2626] flex items-center justify-end gap-0.5">
                                <ArrowDownRight className="w-3 h-3" />
                                {formatXirr(h.xirr)}
                              </span>
                            )
                          ) : (
                            <span className="text-muted font-medium">-</span>
                          )}
                        </td>
                      </tr>

                      {isExpanded && (
                        <tr className="bg-surface-2/70 dark:bg-slate-800/40">
                          <td colSpan={10} className="p-3">
                            <div className="bg-white dark:bg-[#121824] rounded-xl border border-border dark:border-slate-800 p-4 shadow-xs space-y-4">
                              {/* Income & PnL Breakdown Bar */}
                              <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 p-3 bg-surface-2 dark:bg-slate-800/50 rounded-xl border border-border dark:border-slate-800 text-xs">
                                <div>
                                  <span className="text-[10px] uppercase font-bold text-muted block">Realized Capital Gains</span>
                                  <span className="font-extrabold text-foreground dark:text-slate-200">
                                    {formatCleanMoney(h.capital_gains_realized || 0, h.currency)}
                                  </span>
                                </div>
                                <div>
                                  <span className="text-[10px] uppercase font-bold text-muted block">Net Dividends</span>
                                  <span className="font-extrabold text-emerald-600 dark:text-emerald-400">
                                    +{formatCleanMoney(h.dividend_income || 0, h.currency)}
                                  </span>
                                </div>
                                <div>
                                  <span className="text-[10px] uppercase font-bold text-muted block">Total Realized P&L</span>
                                  <span className={`font-extrabold ${(h.realized_pnl || 0) >= 0 ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"}`}>
                                    {formatCleanMoney(h.realized_pnl || 0, h.currency)}
                                  </span>
                                </div>
                                <div>
                                  <span className="text-[10px] uppercase font-bold text-muted block">Fees & Withheld Taxes</span>
                                  <span className="font-semibold text-muted dark:text-muted">
                                    {formatCleanMoney((h.total_fees || 0) + (h.total_taxes || 0), h.currency)}
                                  </span>
                                </div>
                              </div>

                              <div>
                                <h4 className="text-xs font-bold text-[#0F172A] dark:text-white uppercase tracking-wider mb-2.5 flex items-center gap-2">
                                  <Layers className="w-3.5 h-3.5 text-blue-600" />
                                  FIFO Lots Breakdown for {h.symbol}
                                </h4>
                                {h.open_lots && h.open_lots.length > 0 ? (
                                  <table className="w-full text-left text-xs tabular-nums">
                                    <thead>
                                      <tr className="text-muted text-[11px] font-semibold border-b border-border dark:border-slate-800">
                                        <th className="py-1.5 px-2">Lot ID</th>
                                        <th className="py-1.5 px-2">Buy Date</th>
                                        <th className="py-1.5 px-2 text-right">Original Qty</th>
                                        <th className="py-1.5 px-2 text-right">Remaining Qty</th>
                                        <th className="py-1.5 px-2 text-right">Unit Cost Basis</th>
                                      </tr>
                                    </thead>
                                    <tbody className="divide-y divide-border dark:divide-slate-800">
                                      {h.open_lots.map((lot) => (
                                        <tr key={lot.lot_id} className="hover:bg-surface-2 dark:hover:bg-slate-800/50">
                                          <td className="py-1.5 px-2 font-bold text-foreground dark:text-slate-300">#{lot.lot_id}</td>
                                          <td className="py-1.5 px-2 text-muted dark:text-muted">{lot.buy_date}</td>
                                          <td className="py-1.5 px-2 text-right">{formatQty(lot.quantity_original)}</td>
                                          <td className="py-1.5 px-2 text-right font-bold text-[#16A34A] dark:text-emerald-400">{formatQty(lot.quantity_remaining)}</td>
                                          <td className="py-1.5 px-2 text-right font-bold">{formatCleanMoney(lot.cost_per_unit, h.currency)}</td>
                                        </tr>
                                      ))}
                                    </tbody>
                                  </table>
                                ) : (
                                  <div className="text-xs text-muted italic">No open lots remaining.</div>
                                )}
                              </div>
                            </div>
                          </td>
                        </tr>
                      )}
                    </React.Fragment>
                  );
                })
              ) : (
                <tr>
                  <td colSpan={10} className="py-12 text-center text-muted font-medium">
                    {loading ? "Loading positions..." : "No active holdings logged."}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Dedicated Closed Positions Table (Conditional: Only visible if closed positions exist) */}
      {closedHoldings.length > 0 && (
        <div className="getquin-card rounded-card border border-border bg-surface p-5 shadow-card">
          <div className="flex items-center justify-between pb-3 mb-2 border-b border-border">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-muted" />
              <h3 className="text-sm font-bold text-foreground">Closed Positions</h3>
            </div>
            <span className="text-[10px] font-extrabold uppercase bg-surface-2 text-muted px-2 py-0.5 rounded">
              {closedHoldings.length} Sold Out
            </span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="text-[11px] font-bold text-muted border-b border-border">
                  <th className="py-2.5 px-3">Asset</th>
                  <th className="py-2.5 px-3 text-right">Cost Basis</th>
                  <th className="py-2.5 px-3 text-right">Last Price</th>
                  <th className="py-2.5 px-3 text-right">Realized P&L</th>
                  <th className="py-2.5 px-3 text-right">Net P&L</th>
                  <th className="py-2.5 px-3 text-right">XIRR</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border tabular-nums text-foreground">
                {closedHoldings.map((c) => {
                  const initials = c.symbol.replace(/[^a-zA-Z]/g, "").slice(0, 3).toUpperCase();
                  const isPositiveRealized = c.realized_pnl >= 0;
                  const hasXirr = c.xirr !== null && c.xirr !== undefined;
                  const isPositiveXirr = hasXirr && c.xirr! >= 0;
                  const netVal = c.net_pnl !== undefined ? c.net_pnl : c.realized_pnl;
                  const isPositiveNet = netVal >= 0;
                  const netPct = c.net_pnl_pct !== undefined ? c.net_pnl_pct : c.realized_pnl_pct;

                  return (
                    <tr key={c.asset_id} className="hover:bg-surface-2/70 transition-colors">
                      <td className="py-3 px-3">
                        <div className="flex items-center gap-2.5">
                          <div className="w-7 h-7 rounded-lg bg-surface-2 text-muted font-bold text-[10px] flex items-center justify-center border border-border shrink-0">
                            {initials}
                          </div>
                          <div>
                            <div className="font-bold text-foreground text-xs">{c.name || c.symbol}</div>
                            <div className="text-[11px] font-semibold text-muted">{c.symbol}</div>
                          </div>
                        </div>
                      </td>
                      <td className="py-3 px-3 text-right font-semibold text-foreground">
                        {formatCleanMoney(c.total_cost, c.currency)}
                      </td>
                      <td className="py-3 px-3 text-right text-muted">
                        {formatCleanMoney(c.latest_price, c.currency)}
                      </td>

                      {/* 2-Line Realized P&L */}
                      <td className="py-3 px-3 text-right">
                        <div className={`font-bold text-xs ${isPositiveRealized ? "text-gain" : "text-loss"}`}>
                          {formatCleanMoney(c.realized_pnl, c.currency)}
                        </div>
                        <div className={`text-[11px] font-semibold flex items-center justify-end gap-0.5 mt-0.5 ${isPositiveRealized ? "text-gain" : "text-loss"}`}>
                          {isPositiveRealized ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                          <span>{formatNum(Math.abs(c.realized_pnl_pct || 0), 2)}%</span>
                        </div>
                      </td>

                      {/* Net P&L */}
                      <td className="py-3 px-3 text-right">
                        <div className={`font-bold text-xs ${isPositiveNet ? "text-gain" : "text-loss"}`}>
                          {formatCleanMoney(netVal, c.currency)}
                        </div>
                        <div className={`text-[11px] font-semibold flex items-center justify-end gap-0.5 mt-0.5 ${isPositiveNet ? "text-gain" : "text-loss"}`}>
                          {isPositiveNet ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                          <span>{formatNum(Math.abs(netPct || 0), 2)}%</span>
                        </div>
                      </td>

                      {/* XIRR Column */}
                      <td className="py-3 px-3 text-right">
                        {hasXirr ? (
                          isPositiveXirr ? (
                            <span className="font-extrabold text-gain flex items-center justify-end gap-0.5">
                              <ArrowUpRight className="w-3 h-3" />
                              {formatXirr(c.xirr)}
                            </span>
                          ) : (
                            <span className="font-extrabold text-loss flex items-center justify-end gap-0.5">
                              <ArrowDownRight className="w-3 h-3" />
                              {formatXirr(c.xirr)}
                            </span>
                          )
                        ) : (
                          <span className="text-muted font-medium">-</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <TransactionModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onSuccess={loadData}
      />
    </div>
  );
}
