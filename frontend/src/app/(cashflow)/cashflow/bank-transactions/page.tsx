"use client";

import { useCallback, useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { CashflowModal } from "@/components/CashflowModal";

type BankTransaction = {
  payment_id: number; cashflow_id: number | null; account_id: number; account_name: string | null;
  date: string; description: string; amount: number;
};
type Account = { account_id: number; account_name: string; currency?: string };
const today = () => new Date().toISOString().slice(0, 10);

export default function BankTransactionsPage() {
  const [tab, setTab] = useState<"all" | "unlinked">("all");
  const [rows, setRows] = useState<BankTransaction[]>([]);
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [filterAccountId, setFilterAccountId] = useState("ALL");
  const [accountId, setAccountId] = useState("");
  const [date, setDate] = useState(today());
  const [description, setDescription] = useState("");
  const [amount, setAmount] = useState("");
  const [cashflowId, setCashflowId] = useState("");
  const [editingId, setEditingId] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [cashflowModalOpen, setCashflowModalOpen] = useState(false);

  const load = useCallback(async () => {
    try {
      const params = new URLSearchParams({ status: tab, limit: "500" });
      if (filterAccountId !== "ALL") params.set("account_id", filterAccountId);
      const transactions = await apiFetch<BankTransaction[]>("/cashflow/bank-transactions?" + params.toString());
      setRows(transactions || []);
      setError("");
    } catch (e) { setError(e instanceof Error ? e.message : "Unable to load bank transactions"); }
  }, [tab, filterAccountId]);

  useEffect(() => { void load(); }, [load]);

  useEffect(() => {
    let active = true;
    apiFetch<Account[]>("/accounts")
      .then((accountRows) => {
        if (!active) return;
        const availableAccounts = accountRows || [];
        setAccounts(availableAccounts);
        if (availableAccounts.length) setAccountId((current) => current || String(availableAccounts[0].account_id));
      })
      .catch((e) => {
        if (active) setError(e instanceof Error ? e.message : "Unable to load accounts");
      });
    return () => { active = false; };
  }, []);

  const clearForm = () => {
    setEditingId(null); setDescription(""); setAmount(""); setCashflowId(""); setDate(today());
  };

  const changeTab = (nextTab: "all" | "unlinked") => {
    setSelectedIds([]);
    setTab(nextTab);
  };

  const save = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!accountId || !description.trim() || !date || amount === "") return;
    setSaving(true); setError("");
    try {
      const payload = { account_id: Number(accountId), date, description: description.trim(), amount: Number(amount),
        cashflow_id: cashflowId.trim() ? Number(cashflowId) : null };
      await apiFetch(editingId ? "/cashflow/bank-transactions/" + editingId : "/cashflow/bank-transactions", {
        method: editingId ? "PUT" : "POST", body: JSON.stringify(payload),
      });
      clearForm(); await load();
    } catch (e) { setError(e instanceof Error ? e.message : "Unable to save bank transaction"); }
    finally { setSaving(false); }
  };

  const edit = (row: BankTransaction) => {
    setEditingId(row.payment_id); setAccountId(String(row.account_id)); setDate(row.date);
    setDescription(row.description); setAmount(String(row.amount)); setCashflowId(row.cashflow_id ? String(row.cashflow_id) : "");
  };

  const remove = async (row: BankTransaction) => {
    if (!window.confirm('Delete "' + row.description + '"?')) return;
    try { await apiFetch("/cashflow/bank-transactions/" + row.payment_id, { method: "DELETE" }); await load(); }
    catch (e) { setError(e instanceof Error ? e.message : "Unable to delete bank transaction"); }
  };

  return <div className="space-y-6">
    <PageHeader title="Bank transactions" description="Account movements with their own dates and descriptions." />
    <div className="flex gap-2 border-b border-border">
      {(["all", "unlinked"] as const).map((value) => <button key={value} onClick={() => changeTab(value)}
        className={"px-4 py-2 text-sm font-semibold " + (tab === value ? "border-b-2 border-primary text-foreground" : "text-muted-foreground")}>
        {value === "all" ? "All transactions" : "Unlinked"}
      </button>)}
    </div>
    <label className="block w-full max-w-sm text-sm">Filter by account
      <select aria-label="Filter by account" className="mt-1 w-full rounded-control border border-border bg-background p-2"
        value={filterAccountId} onChange={(e) => { setSelectedIds([]); setFilterAccountId(e.target.value); }}>
        <option value="ALL">All accounts</option>
        {accounts.map((a) => <option key={a.account_id} value={a.account_id}>{a.account_name}</option>)}
      </select>
    </label>
    {error && <p role="alert" className="rounded-control bg-loss-soft p-3 text-sm text-loss">{error}</p>}
    <form onSubmit={save} className="grid gap-3 rounded-card border border-border bg-surface p-4 md:grid-cols-6">
      <label className="text-sm">Account<select className="mt-1 w-full rounded-control border border-border bg-background p-2" value={accountId} onChange={(e) => setAccountId(e.target.value)} required>
        {accounts.map((a) => <option key={a.account_id} value={a.account_id}>{a.account_name}</option>)}
      </select></label>
      <label className="text-sm">Date<input className="mt-1 w-full rounded-control border border-border bg-background p-2" type="date" value={date} onChange={(e) => setDate(e.target.value)} required /></label>
      <label className="text-sm md:col-span-2">Description<input className="mt-1 w-full rounded-control border border-border bg-background p-2" value={description} onChange={(e) => setDescription(e.target.value)} required maxLength={500} /></label>
      <label className="text-sm">Signed amount<input className="mt-1 w-full rounded-control border border-border bg-background p-2" type="number" step="0.01" value={amount} onChange={(e) => setAmount(e.target.value)} required /></label>
      <label className="text-sm">Cashflow ID (optional)<input className="mt-1 w-full rounded-control border border-border bg-background p-2" type="number" min="1" value={cashflowId} onChange={(e) => setCashflowId(e.target.value)} /></label>
      <div className="flex items-end gap-2 md:col-span-6"><Button type="submit" disabled={saving}>{saving ? "Saving…" : editingId ? "Save changes" : "Add transaction"}</Button>
        {editingId && <Button type="button" variant="outline" onClick={clearForm}>Cancel edit</Button>}</div>
    </form>
    {selectedIds.length > 0 && <div className="flex items-center justify-between rounded-card border border-primary/30 bg-primary/5 p-3">
      <span className="text-sm font-medium">{selectedIds.length} transaction{selectedIds.length === 1 ? "" : "s"} selected</span>
      <Button type="button" onClick={() => setCashflowModalOpen(true)}>Create cashflow ({selectedIds.length})</Button>
    </div>}
    <div className="overflow-x-auto rounded-card border border-border">
      <table className="w-full text-left text-sm"><thead className="bg-surface-2 text-muted-foreground"><tr><th className="p-3">Select</th><th className="p-3">Date</th><th className="p-3">Description</th><th className="p-3">Account</th><th className="p-3">Amount</th><th className="p-3">Cashflow</th><th className="p-3">Actions</th></tr></thead>
        <tbody>{rows.map((row) => <tr key={row.payment_id} className="border-t border-border"><td className="p-3"><input type="checkbox" aria-label={`Select ${row.description}`} disabled={row.cashflow_id !== null} checked={selectedIds.includes(row.payment_id)} onChange={(event) => setSelectedIds((current) => event.target.checked ? [...current, row.payment_id] : current.filter((id) => id !== row.payment_id))} /></td><td className="p-3">{row.date}</td><td className="p-3">{row.description}</td><td className="p-3">{row.account_name || ("Account #" + row.account_id)}</td><td className="p-3">{row.amount.toFixed(2)}</td><td className="p-3">{row.cashflow_id ?? "Unlinked"}</td><td className="flex gap-2 p-3"><button className="text-primary" onClick={() => edit(row)}>Edit</button><button className="text-loss" onClick={() => void remove(row)}>Delete</button></td></tr>)}
          {!rows.length && <tr><td className="p-6 text-center text-muted-foreground" colSpan={7}>No bank transactions found.</td></tr>}</tbody></table>
    </div>
    <CashflowModal isOpen={cashflowModalOpen} onClose={() => setCashflowModalOpen(false)}
      onSuccess={() => { setSelectedIds([]); void load(); }}
      selectedBankTransactions={rows.filter((row) => selectedIds.includes(row.payment_id))} />
  </div>;
}
