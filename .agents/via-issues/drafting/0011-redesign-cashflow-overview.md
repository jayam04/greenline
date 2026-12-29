# 0011: Redesign cashflow overview

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The cashflow overview combines income, spending, net balance, and flow visualization. The redesign should make the period and category story easier to scan while keeping range and currency behavior intact.

## Scope
- In scope: Cashflow overview layout, metric summaries, Sankey visualization, and range controls.
- Out of scope: Cashflow calculations, payment categorization, and transaction management.

## Acceptance criteria
- [ ] Income, spending, and net balance are clearly presented across responsive sizes.
- [ ] Range selection, currency display, and chart values preserve current behavior.
- [ ] Loading, empty, and error states are accessible.
- [ ] Sankey and dashboard regression tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(cashflow)/cashflow/page.tsx` | edit | Redesign the cashflow overview route. |
| `frontend/src/components/SankeyChart.tsx` | edit | Align the flow visualization. |
| `frontend/src/components/MetricCard.tsx` | edit | Align cashflow summary cards. |
| `frontend/src/__tests__/SankeyMultiLayer.test.tsx` | edit | Preserve flow chart behavior. |
| `frontend/src/__tests__/NoScrollDashboards.test.tsx` | edit | Verify dashboard layout boundaries. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve all cashflow totals and date-range semantics.
