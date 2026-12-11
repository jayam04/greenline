# 0006: Redesign investment portfolio page

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The investment portfolio page is a primary summary of performance and positions. Its hierarchy and layout should match the shared redesign while preserving portfolio metrics, filtering, and navigation.

## Scope
- In scope: Portfolio page layout, summary cards, chart presentation, and responsive states.
- Out of scope: Portfolio calculations, API changes, and holdings or transaction page redesigns.

## Acceptance criteria
- [ ] Portfolio metrics and chart are readable at desktop and mobile widths.
- [ ] Existing date/range controls, values, and navigation work as before.
- [ ] Loading, empty, and failure states are covered.
- [ ] Portfolio-specific regression checks pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(investing)/investments/page.tsx` | edit | Redesign the portfolio route. |
| `frontend/src/components/MetricCard.tsx` | edit | Align portfolio metrics with shared card patterns. |
| `frontend/src/components/NetWorthChart.tsx` | edit | Align portfolio chart presentation. |
| `frontend/src/__tests__/NetBalanceAndXirr.test.tsx` | edit | Protect existing portfolio metric behavior. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve all calculations and currency conversion behavior.
