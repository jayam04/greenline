# 0013: Redesign bank transactions

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The bank transactions route presents account movements and supports filtering and entry workflows. The redesign should clarify account context and transaction status while retaining current behavior.

## Scope
- In scope: Bank transaction page layout, account filtering, and transaction form presentation.
- Out of scope: Bank reconciliation logic, cashflow accounting rules, and API changes.

## Acceptance criteria
- [ ] Account filter and transaction data are clear on desktop and mobile.
- [ ] Existing filtering, tabs, and transaction creation/edit workflows remain functional.
- [ ] Loading, empty, and error states are accessible.
- [ ] Bank transaction regression tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(cashflow)/cashflow/bank-transactions/page.tsx` | edit | Redesign the bank transactions route. |
| `frontend/src/components/CashflowModal.tsx` | edit | Align bank movement form styling. |
| `frontend/src/__tests__/BankTransactionsPage.test.tsx` | edit | Verify filters and list behavior. |
| `frontend/src/__tests__/CashflowModalMultiCurrency.test.tsx` | edit | Protect amount and currency entry behavior. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve account selection and currency semantics.
