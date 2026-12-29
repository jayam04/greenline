# 0021: Create a cashflow transaction from selected bank transactions

**Status:** Implementing  
**Created:** 2026-12-14   **Last updated:** 2026-12-14  
**Parent issue:** N/A   **Sub-issues:** N/A  
**Depends on:** N/A

## Problem / Goal
Bank transactions are stored as dated account payments, and unlinked rows cannot currently be turned into categorized cashflow transactions from the bank transactions page. Re-entering their payment details to create a cashflow transaction risks duplicating account movements. Users need to select one or more unlinked bank rows, review and categorize them in the existing cashflow form, and attach those same payment records to one cashflow transaction.

## Scope
- In scope: Select one or more unlinked bank transactions; open the existing cashflow form prefilled with the selected payments; group them under one cashflow transaction; add an API path that atomically links the existing payment records without duplicating them; preserve existing cashflow creation behavior.
- Out of scope: Automatically assigning categories, creating one cashflow transaction per selected row, editing the selected bank payment details in the cashflow form, changing bank reconciliation/import behavior, and database migrations.

## Acceptance criteria
- [x] Unlinked rows are selectable in the All and Unlinked views; linked rows cannot be selected. The page shows the current selection count and a Create cashflow action when one or more rows are selected.
- [x] Changing the account filter or status tab clears the selection so hidden or stale rows cannot be submitted.
- [x] Selecting one row or multiple rows opens the existing cashflow form with one grouped cashflow transaction. The form defaults the title to the row description for one row or “Multiple bank transactions” for several, and defaults the parent date to the earliest selected payment date; the user may review and edit these parent fields and complete category allocations.
- [x] Selected payment account, signed amount, description, and individual date remain unchanged and are displayed as source payments in the form.
- [ ] The request identifies the selected existing payments with unique `bank_transaction_ids`; it does not also submit duplicate payment creation data. Existing cashflow creation using ordinary `payments` continues to work.
- [ ] The API verifies all selected IDs belong to the current user and remain unlinked, validates the cashflow balance using those stored payments, and atomically creates the parent/items and links every selected payment. It creates no duplicate payment rows.
- [ ] Missing, duplicate, foreign-owned, already-linked, or unbalanced selections fail without partial changes. The UI displays the error and retains the selection for correction or retry.
- [ ] On success, the form closes, the selection clears, and refreshed rows show their new cashflow link.
- [ ] Frontend selection/form tests and backend linking/rollback tests pass, including the existing ordinary cashflow create flow.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(cashflow)/cashflow/bank-transactions/page.tsx` | edit | Add safe selection, selected-count action, form handoff, and refresh/reset behavior. |
| `frontend/src/components/CashflowModal.tsx` | edit | Prefill and display selected source payments while collecting the cashflow title, date, and category allocations. |
| `services/networth/app/schemas/schemas.py` | edit | Add the optional existing-bank-payment ID input to cashflow creation. |
| `services/networth/app/api/routers/cashflow.py` | edit | Validate and atomically attach existing bank payments without duplicating rows. |
| `frontend/src/__tests__/BankTransactionsPage.test.tsx` | edit | Cover selection, filtering, grouped form handoff, success, and error retention. |
| `services/networth/tests/test_bank_transactions.py` | edit | Cover atomic linking, preserved payment data, invalid selections, rollback, and compatibility. |
| `.agents/changelog.md` | edit | Record implementation and verification per repository policy. |

## Implementation plan
1. Add failing frontend and backend coverage before implementation. Cover one/multiple row selection, linked-row exclusion, selection reset, modal prefill and preservation, successful linking without duplicate payments, invalid/stale IDs, rollback, and legacy cashflow creation using ordinary payments.
2. Add bank-row selection state and checkboxes to the bank-transactions table. Permit selection only for rows with `cashflow_id === null`; show the selected count and Create cashflow action; clear selection when the status tab or account filter changes.
3. Extend `CashflowModal` with an optional selected-bank-transactions mode. Prefill source account movements, signed amounts, title, and earliest parent date; keep account, amount, description, and per-payment date read-only while allowing the user to edit the parent title/date and complete category allocations. Derive the transaction currency from the selected account currencies using the existing EUR fallback for mixed currencies. Submit `bank_transaction_ids` rather than ordinary `payments` in this mode. Preserve selection on cancel or errors; clear it and refresh rows after success.
4. Extend `CashflowTransactionCreate` with optional `bank_transaction_ids` and make ordinary `payments` optional at the schema boundary. In the create endpoint, require exactly one non-empty payment source. For bank IDs, reject duplicates, select only current-user unlinked rows with row-level locking, and require the selected row count to match the unique requested ID count. Feed those stored rows through the existing account ownership, currency, transfer, and balancing logic. Create the parent and category items, attach the existing payment rows without changing their source fields, and commit all mutations atomically. Keep cache invalidation and history recalculation based on the parent and source payment dates. Leave the existing ordinary-payment create path unchanged.
5. Run the focused frontend and backend tests, TypeScript, lint, and the full applicable test suites; confirm `git diff --check` and changelog JSON validity.

## Progress log
- 2026-12-14 — User approved the plan; moved the issue to Implementing and wrote failing frontend/backend regression coverage before implementation.
- 2026-12-14 — Added unlinked row selection, modal prefill and source-payment review, and API support for locking and linking existing bank payments without creating duplicates. Added backend validation and ordinary-payment compatibility coverage.
- 2026-12-14 — Frontend Vitest passed: 46 files, 278 tests. Focused bank transaction and cashflow modal tests passed: 2 files, 6 tests. TypeScript, lint, Python compileall, and diff checks passed; lint reported 11 existing warnings. Backend pytest could not collect because `aio_pika` is not installed in the environment.

## Proof of changes
Frontend full suite: `npx vitest run` — 46 test files and 278 tests passed. Focused suite: `npx vitest run src/__tests__/BankTransactionsPage.test.tsx src/__tests__/CashflowModalMultiCurrency.test.tsx --reporter=dot` — 2 files and 6 tests passed. `npx tsc --noEmit`, `npm run lint`, Python `compileall`, and `git diff --check` passed; lint emitted 11 warnings. Backend `pytest -q tests/test_bank_transactions.py` did not collect because `aio_pika` is missing (`ModuleNotFoundError`). Backend runtime behavior remains unverified until the dependency is available.

## Notes / Decisions
- This is a standalone issue because the existing frontend redesign parent excludes backend/API changes, despite the feature appearing on its bank transactions route.
- Only unlinked bank rows are eligible; linked rows remain non-selectable to prevent duplicate cashflow classification.
- The cashflow form keeps source payment details read-only; users can return to the bank transactions page to correct those details.
- Multiple selected rows create one cashflow parent. Each source payment retains its account, signed amount, description, and date; the parent date defaults to the earliest selected payment date.
- The API accepts either ordinary new `payments` or `bank_transaction_ids` for cashflow creation, not both. Linking and parent/item creation must commit atomically.
- No database migration is expected because bank payments already have a nullable `cashflow_id` relationship.
- Main integrity risk is concurrent reuse of selected payment IDs; lock the eligible rows and create/link/commit within one database transaction. Any validation failure must leave both the selected payments and cashflow tables unchanged.
- Reuse the cashflow endpoint's current currency conversion, transfer inference, balancing tolerance, cache invalidation, and history recalculation behavior rather than adding a second financial calculation path.
- Issue remains Implementing until backend tests can run and the user confirms the completed work.
