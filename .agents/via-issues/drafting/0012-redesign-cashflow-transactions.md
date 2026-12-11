# 0012: Redesign cashflow transactions

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The cashflow transactions ledger supports reviewing, filtering, and editing financial movements. A cohesive redesign should improve scanning and responsive use while retaining the existing ledger and modal behavior.

## Scope
- In scope: Cashflow transaction route, ledger layout, and transaction modal presentation.
- Out of scope: Payment matching, category calculations, financial rules, and API changes.

## Acceptance criteria
- [ ] Ledger data, filters, pagination, and create/edit actions remain functional.
- [ ] Mobile and desktop layouts support the existing transaction workflow.
- [ ] Loading, empty, and error states are accessible.
- [ ] Ledger and infinite-scroll regression checks pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(cashflow)/cashflow/transactions/page.tsx` | edit | Redesign the cashflow transactions route. |
| `frontend/src/components/TransactionLedger.tsx` | edit | Align ledger presentation and controls. |
| `frontend/src/components/CashflowModal.tsx` | edit | Align cashflow entry form presentation. |
| `frontend/src/__tests__/CashflowLedger.test.tsx` | edit | Verify ledger behavior. |
| `frontend/src/__tests__/test_e2e_infinite_scroll_cashflow.test.tsx` | edit | Preserve scrolling and pagination behavior. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve transaction amounts, dates, category values, and mutation semantics.
