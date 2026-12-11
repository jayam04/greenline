# 0008: Redesign investment transactions

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The investment transaction route supports reviewing and managing trades. The redesign should make dense transaction data and actions clearer while retaining all existing trade workflows.

## Scope
- In scope: Investment transaction page, ledger presentation, and transaction modal styling.
- Out of scope: FIFO, tax, fee, or cost-basis logic and changes to transaction APIs.

## Acceptance criteria
- [ ] Investment transactions are responsive and readable with existing filters and actions.
- [ ] Create/edit flows, transaction direction, and fee/tax displays behave as before.
- [ ] Loading, empty, and error states are accessible.
- [ ] Transaction ledger and direction regression tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(investing)/investments/transactions/page.tsx` | edit | Redesign the investment transactions route. |
| `frontend/src/components/TransactionLedger.tsx` | edit | Align shared transaction rows and controls. |
| `frontend/src/components/TransactionModal.tsx` | edit | Align trade form presentation. |
| `frontend/src/__tests__/TransactionsLedger.test.tsx` | edit | Verify ledger behavior and presentation. |
| `frontend/src/__tests__/InvestmentTransactionDirections.test.tsx` | edit | Preserve direction and amount behavior. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve financial values, transaction semantics, and mutation behavior.
