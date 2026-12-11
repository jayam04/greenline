# 0005: Redesign overview dashboard

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The overview combines net worth, portfolio performance, account summaries, annual insights, and community content. Its layout should make important financial information easier to scan while retaining the existing data and interactions.

## Scope
- In scope: Overview dashboard hierarchy, responsive layout, charts/cards, and embedded community panel presentation.
- Out of scope: Financial calculations, API contracts, and community functionality changes.

## Acceptance criteria
- [ ] Overview content has clear visual hierarchy at desktop and mobile widths.
- [ ] Existing dashboard data, currency handling, chart controls, and community interactions remain functional.
- [ ] Loading, empty, and error states remain understandable and accessible.
- [ ] Relevant overview and community component tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/page.tsx` | edit | Redesign the overview page composition. |
| `frontend/src/components/NetWorthChart.tsx` | edit | Align chart presentation with the new dashboard. |
| `frontend/src/components/AllocationChart.tsx` | edit | Align allocation visualization and labels. |
| `frontend/src/__tests__/HomePageUnified.test.tsx` | edit | Verify overview content and behavior. |
| `frontend/src/__tests__/CommunityComponents.test.tsx` | edit | Verify embedded community UI behavior. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Keep all financial values and community data behavior unchanged.
