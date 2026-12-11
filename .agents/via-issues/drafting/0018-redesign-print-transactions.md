# 0018: Redesign print transactions view

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The print transactions route is a specialized view that must remain legible on paper and in print preview while matching the redesigned transaction experience.

## Scope
- In scope: Print-specific layout, typography, table readability, and print stylesheet behavior.
- Out of scope: Transaction data, print/export semantics, and the interactive ledger route.

## Acceptance criteria
- [ ] Print preview and printed output remain legible without interactive navigation elements.
- [ ] Transaction values, dates, and ordering match the source data.
- [ ] Screen and print layouts remain usable and accessible.
- [ ] Print route behavior is covered by an appropriate test or documented manual print check.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(cashflow)/cashflow/transactions/print/page.tsx` | edit | Redesign the print route. |
| `frontend/src/app/globals.css` | edit | Define print-specific styles consistent with the new design. |
| `frontend/src/components/PrintTransactionsDialog.tsx` | edit | Align print setup controls if required. |
| `frontend/src/__tests__/PrintTransactionsPage.test.tsx` | add | Verify print content and route structure. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve print content, transaction ordering, and existing print behavior.
