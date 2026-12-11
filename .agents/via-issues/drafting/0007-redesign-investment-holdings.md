# 0007: Redesign investment holdings

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The holdings route presents security-level positions and can become difficult to scan across many rows. The redesign should improve grouping and readability without changing position data or existing controls.

## Scope
- In scope: Holdings page layout, table/card readability, responsive presentation, and existing filters.
- Out of scope: Position calculations, trade mutations, and portfolio page changes.

## Acceptance criteria
- [ ] Holdings remain readable and usable on desktop and narrow screens.
- [ ] Sorting, filters, totals, and row information retain current behavior.
- [ ] Empty and loading states are visually consistent and accessible.
- [ ] Holdings regression tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(investing)/investments/holdings/page.tsx` | edit | Redesign the holdings route. |
| `frontend/src/components/AllocationChart.tsx` | edit | Align holdings allocation presentation where used. |
| `frontend/src/__tests__/HoldingsTable.test.tsx` | edit | Verify holdings data presentation and controls. |
| `frontend/src/__tests__/NoScrollDashboards.test.tsx` | edit | Guard against layout overflow regressions. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve position values, trade links, and existing filters.
