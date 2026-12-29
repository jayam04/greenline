# 0010: Redesign investment discrepancies and reconciliation

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The discrepancies route helps users identify and resolve mismatches between tracked investment records. Its severity and reconciliation actions should be easier to understand without changing reconciliation rules.

## Scope
- In scope: Discrepancy summaries, reconciliation table, and responsive action presentation.
- Out of scope: Reconciliation algorithms, data mutations, and API behavior.

## Acceptance criteria
- [ ] Discrepancy status and resolution actions are visually distinct and accessible.
- [ ] Existing reconciliation behavior and data remain unchanged.
- [ ] Loading, empty, and error states are covered.
- [ ] Discrepancy page regression tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(investing)/investments/discrepancies/page.tsx` | edit | Redesign the reconciliation route. |
| `frontend/src/components/PageHeader.tsx` | edit | Align the route header if required by the approved design. |
| `frontend/src/__tests__/DiscrepanciesPage.test.tsx` | edit | Verify discrepancy states and actions. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve reconciliation behavior and all underlying investment records.
