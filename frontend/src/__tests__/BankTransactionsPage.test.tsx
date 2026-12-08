import { beforeEach, describe, expect, it, vi } from "vitest";
import React from "react";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import BankTransactionsPage from "@/app/(cashflow)/cashflow/bank-transactions/page";
import * as api from "@/lib/api";

vi.mock("@/lib/api", () => ({ apiFetch: vi.fn() }));

const accounts = [
  { account_id: 1, account_name: "Everyday Bank", currency: "EUR" },
  { account_id: 2, account_name: "Savings Bank", currency: "EUR" },
];

const transactions = [
  { payment_id: 10, cashflow_id: 101, account_id: 1, account_name: "Everyday Bank", date: "2026-03-01", description: "Groceries", amount: -30 },
  { payment_id: 20, cashflow_id: null, account_id: 2, account_name: "Savings Bank", date: "2026-03-02", description: "Interest", amount: 5 },
];

describe("BankTransactionsPage account filter", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (api.apiFetch as ReturnType<typeof vi.fn>).mockImplementation(async (endpoint: string) => {
      if (endpoint === "/accounts") return accounts;
      if (endpoint.startsWith("/cashflow/bank-transactions")) {
        const query = new URLSearchParams(endpoint.split("?")[1]);
        const status = query.get("status");
        const accountId = query.get("account_id");
        return transactions.filter((row) =>
          (!accountId || row.account_id === Number(accountId)) &&
          (status !== "unlinked" || row.cashflow_id === null)
        );
      }
      return [];
    });
  });

  it("filters both tabs by account without changing the form account", async () => {
    render(<BankTransactionsPage />);

    await waitFor(() => expect(screen.getByText("Groceries")).toBeInTheDocument());
    const formAccount = screen.getByLabelText("Account") as HTMLSelectElement;
    expect(formAccount.value).toBe("1");

    const accountFilter = screen.getByRole("combobox", { name: "Filter by account" });
    fireEvent.change(accountFilter, { target: { value: "2" } });

    await waitFor(() => expect(screen.getByText("Interest")).toBeInTheDocument());
    expect(screen.queryByText("Groceries")).not.toBeInTheDocument();
    expect(api.apiFetch).toHaveBeenCalledWith("/cashflow/bank-transactions?status=all&limit=500&account_id=2");
    expect(formAccount.value).toBe("1");

    fireEvent.click(screen.getByRole("button", { name: "Unlinked" }));
    await waitFor(() => expect(api.apiFetch).toHaveBeenCalledWith(
      "/cashflow/bank-transactions?status=unlinked&limit=500&account_id=2"
    ));
    expect((screen.getByRole("combobox", { name: "Filter by account" }) as HTMLSelectElement).value).toBe("2");
  });
});
