import { beforeEach, describe, expect, it, vi } from "vitest";
import React from "react";
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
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
  { payment_id: 30, cashflow_id: null, account_id: 1, account_name: "Everyday Bank", date: "2026-03-01", description: "Utilities", amount: -20 },
];

const categories = [
  { category_id: 501, name: "Household", category_type: "EXPENSE", effective_label: "ESSENTIAL" },
];

describe("BankTransactionsPage account filter", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (api.apiFetch as ReturnType<typeof vi.fn>).mockImplementation(async (endpoint: string) => {
      if (endpoint === "/accounts") return accounts;
      if (endpoint === "/categories") return categories;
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

  it("selects only unlinked rows and clears selection when the account filter changes", async () => {
    render(<BankTransactionsPage />);

    await screen.findByText("Utilities");
    expect(screen.getByRole("checkbox", { name: "Select Groceries" })).toBeDisabled();

    fireEvent.click(screen.getByRole("checkbox", { name: "Select Interest" }));
    expect(screen.getByRole("button", { name: "Create cashflow (1)" })).toBeInTheDocument();

    fireEvent.change(screen.getByRole("combobox", { name: "Filter by account" }), { target: { value: "2" } });
    await waitFor(() => expect(screen.queryByRole("button", { name: /Create cashflow/ })).not.toBeInTheDocument());

    fireEvent.click(screen.getByRole("checkbox", { name: "Select Interest" }));
    expect(screen.getByRole("button", { name: "Create cashflow (1)" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Unlinked" }));
    await waitFor(() => expect(screen.queryByRole("button", { name: /Create cashflow/ })).not.toBeInTheDocument());
  });

  it("groups selected bank payments into one reviewed cashflow without posting duplicate payments", async () => {
    render(<BankTransactionsPage />);

    await screen.findByText("Utilities");
    fireEvent.click(screen.getByRole("checkbox", { name: "Select Interest" }));
    fireEvent.click(screen.getByRole("checkbox", { name: "Select Utilities" }));
    fireEvent.click(screen.getByRole("button", { name: "Create cashflow (2)" }));

    const dialog = screen.getByRole("dialog");
    await waitFor(() => expect(screen.getByPlaceholderText("e.g. Dinner with friends, August Salary")).toHaveValue("Multiple bank transactions"));
    expect(within(dialog).getByLabelText("Date")).toHaveValue("2026-03-01");
    expect(within(dialog).getByRole("button", { name: "Cancel" })).toBeInTheDocument();

    const amounts = within(dialog).getAllByPlaceholderText("0.00");
    expect(amounts[0]).toHaveValue(20);
    expect(amounts[1]).toHaveValue(5);
    expect(amounts[0]).toBeDisabled();
    expect(amounts[1]).toBeDisabled();
    expect(within(dialog).getByLabelText("Source account 1")).toBeDisabled();
    fireEvent.change(amounts[2], { target: { value: "15" } });
    fireEvent.change(within(dialog).getByPlaceholderText("Item description (e.g. Dinner share, Groceries, Base Salary)"), { target: { value: "Combined bank activity" } });
    fireEvent.click(within(dialog).getByRole("button", { name: "Record Transaction" }));

    await waitFor(() => expect(api.apiFetch).toHaveBeenCalledWith("/cashflow", expect.objectContaining({ method: "POST" })));
    const call = (api.apiFetch as ReturnType<typeof vi.fn>).mock.calls.find(([endpoint]) => endpoint === "/cashflow");
    const payload = JSON.parse(call?.[1]?.body as string);
    expect(payload.bank_transaction_ids).toEqual(expect.arrayContaining([20, 30]));
    expect(payload).not.toHaveProperty("payments");
    expect(payload.transaction_date).toBe("2026-03-01");
    expect(payload.items[0].amount).toBe(15);
  });

  it("keeps the selection and shows an error when linking fails", async () => {
    render(<BankTransactionsPage />);

    await screen.findByText("Utilities");
    fireEvent.click(screen.getByRole("checkbox", { name: "Select Utilities" }));
    fireEvent.click(screen.getByRole("button", { name: "Create cashflow (1)" }));
    const dialog = screen.getByRole("dialog");
    await waitFor(() => expect(screen.getByPlaceholderText("e.g. Dinner with friends, August Salary")).toHaveValue("Utilities"));
    fireEvent.change(within(dialog).getAllByPlaceholderText("0.00")[1], { target: { value: "20" } });
    fireEvent.change(within(dialog).getByPlaceholderText("Item description (e.g. Dinner share, Groceries, Base Salary)"), { target: { value: "Utilities" } });
    (api.apiFetch as ReturnType<typeof vi.fn>).mockImplementation(async (endpoint: string) => {
      if (endpoint === "/accounts") return accounts;
      if (endpoint === "/categories") return categories;
      if (endpoint === "/cashflow") throw new Error("Bank transaction is already linked");
      if (endpoint.startsWith("/cashflow/bank-transactions")) return transactions;
      return [];
    });
    fireEvent.click(within(dialog).getByRole("button", { name: "Record Transaction" }));

    expect(await within(dialog).findByText("Bank transaction is already linked")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Create cashflow (1)" })).toBeInTheDocument();
  });
});
