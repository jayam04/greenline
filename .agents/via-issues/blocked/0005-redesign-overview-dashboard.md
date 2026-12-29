# 0005: Redesign overview dashboard

**Status:** Blocked  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The overview combines net worth, portfolio performance, account summaries, annual insights, and community content. Its layout should make important financial information easier to scan while retaining the existing data and interactions.

## Scope
- In scope: Overview dashboard hierarchy, responsive layout, charts/cards, embedded community panel presentation, and clear loading, empty, and request-error states.
- Out of scope: Financial calculations, API contracts, route destinations, and community service behavior.

## Acceptance criteria
- [ ] Overview content has clear visual hierarchy at desktop and mobile widths, with financial information first and community below it.
- [ ] Existing dashboard data, currency handling, chart controls, and community interactions remain functional.
- [ ] Loading, empty, partial-failure, and request-error states remain understandable and accessible; failed requests can be retried without hiding successfully loaded sections.
- [ ] The embedded community panel has a bounded feed area, with existing posting, sorting, commenting, and expand behavior retained.
- [ ] Relevant overview, chart, and community component tests pass.
- [ ] Desktop and mobile visual review covers all five palettes in light and dark modes.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/page.tsx` | edit | Reorder and redesign the overview composition, handle partial request failures, and provide retry feedback. |
| `frontend/src/components/NetWorthChart.tsx` | edit | Refine the timeline presentation and readable interaction details for the wider finance-first layout. |
| `frontend/src/components/AllocationChart.tsx` | edit | Refine allocation presentation and provide clear focus/hover affordances. |
| `frontend/src/components/CommunityPanel.tsx` | edit | Add an opt-in bounded overview presentation while preserving the existing default and expand behavior; distinguish feed errors from empty state and support retry. |
| `frontend/src/__tests__/HomePageUnified.test.tsx` | edit | Cover overview hierarchy, retained data behavior, loading/empty/error/partial-failure and retry states. |
| `frontend/src/__tests__/CommunityComponents.test.tsx` | edit | Cover overview presentation, feed state distinctions/retry, and retained community interactions. |

## Implementation plan
1. Write failing tests first for finance-first content ordering, existing chart range and currency behavior, overview loading and empty states, partial request failures with successful sections retained, and retry behavior.
2. Add failing community component tests for its new opt-in overview presentation, bounded feed viewport, loading/empty/error distinction, retry, and retained posting, sorting, comment, and expand interactions.
3. Redesign `page.tsx` as a full-width finance overview: net worth value and timeline first, allocation and annual summary second, and community last. Keep the existing page title in sync with shared navigation and do not alter calculations or endpoints.
4. Refine `NetWorthChart` and `AllocationChart` for the wider layout, legible labels, and clear pointer/focus affordances. Preserve timeframe controls, values, currency conversion, and the current SVG chart implementation.
5. Add an optional `presentation` prop to `CommunityPanel`, defaulting to its existing standalone layout. In the overview presentation, use a bounded, internally scrollable feed; retain the existing composer, sorting, posts/comments, and expand action. Add an accessible feed error message and retry control.
6. Track dashboard request failures per existing data source. Show an accessible dashboard notice with a retry action when one or more requests fail, preserve successfully loaded sections, and keep successful empty responses distinct from failures.
7. Run focused overview/community/chart tests, `npx tsc --noEmit`, `npm run lint`, and full `npx vitest run` from `frontend/`. Review desktop and mobile screenshots in all five palettes and both modes, writing screenshot artifacts to `/tmp`.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.
- 2026-12-11 — User approved a finance-first layout with the community panel below the financial overview, on desktop and mobile.
- 2026-12-11 — User approved the implementation plan. Added `CommunityPanel.tsx` to the file list because the selected bounded embedded presentation needs an explicit component API/style change.
- 2026-12-11 — Moved to Blocked because dependency 0003 is still Implementing and dependency 0004 is still Drafting. No dashboard code changes are authorized until both dependencies are Complete.

## Proof of changes
No implementation files changed. The relevant existing tests were run during planning: `npx vitest run src/__tests__/HomePageUnified.test.tsx src/__tests__/CommunityComponents.test.tsx` — 16 tests passed across 2 files. Tracker-only planning update; full implementation verification remains pending.

## Notes / Decisions
- User selected finance-first ordering and confirmed that mobile uses the same order: net worth/performance, allocation and annual summary, then community.
- The bounded community feed with its existing expand control was the recommended default; the user did not select a different presentation.
- Hairline MCP was consulted for Revenue Chart and Metric Bento references. Use their hierarchy, hairline grid, hover readout, and reduced-motion ideas as design references; do not install them or add UI dependencies. Keep the local custom charts and existing API/data model.
- The Hairline community search found no matching dashboard feed component; preserve the existing Greenline CommunityPanel behavior.
- Blocked until Issues 0003 and 0004 are Complete. The implementation plan is already approved; when both dependencies are complete, this issue may move to Implementing without another plan approval.
