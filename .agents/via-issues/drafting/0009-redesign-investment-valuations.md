# 0009: Redesign investment valuations

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The valuations route presents historical portfolio values and date-sensitive comparisons. A clearer visual structure should help users interpret trends and selected snapshots without changing valuation data.

## Scope
- In scope: Valuations route, chart/table hierarchy, and snapshot date controls.
- Out of scope: Valuation calculations, snapshot generation, and portfolio API changes.

## Acceptance criteria
- [ ] Historical values and date controls are clear at desktop and mobile widths.
- [ ] Snapshot selection, chart values, and currency display retain existing behavior.
- [ ] Empty and loading states are accessible.
- [ ] Valuation route tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(investing)/investments/valuations/page.tsx` | edit | Redesign the valuations route. |
| `frontend/src/components/SnapshotDateControl.tsx` | edit | Align snapshot selection controls. |
| `frontend/src/components/NetWorthChart.tsx` | edit | Align historical valuation chart styling. |
| `frontend/src/__tests__/ValuationsPage.test.tsx` | edit | Verify valuation interactions and values. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve historical values and date-selection semantics.
