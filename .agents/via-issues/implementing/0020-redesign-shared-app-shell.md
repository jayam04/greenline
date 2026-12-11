# 0020: Redesign the shared app shell

**Status:** Implementing  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0004   **Sub-issues:** N/A  
**Depends on:** 0003, 0019

## Problem / Goal
The shared navigation and page frame need a consistent, theme-aware visual hierarchy and reliable keyboard behavior across desktop and mobile. The current frame uses a fixed desktop sidebar and a mobile drawer; those familiar navigation patterns should remain while their styling, focus treatment, and layout tests are brought in line with the approved design foundation.

## Scope
- In scope: Existing sidebar presentation and interaction states, shared responsive frame, and page header styling.
- Out of scope: New routes, changing navigation labels or destinations, sidebar collapse/resize/workspace features, authentication changes, and route-specific page redesigns.

## Acceptance criteria
- [x] The desktop sidebar retains its 256px width and all current route destinations and active-route behavior.
- [x] The mobile brand header and drawer remain usable; Escape, backdrop, navigation, and close controls behave accessibly with focus returned appropriately.
- [x] Sidebar surfaces, borders, hover, active, focus, profile, and theme controls use semantic theme tokens across all five palettes and both modes.
- [x] PageHeader retains its existing props and exposes a consistent title/description/actions hierarchy.
- [x] ClientLayout preserves login, print, and cashflow transaction special cases and uses the dynamic viewport minimum-height contract.
- [x] Sidebar and ClientLayout tests, typecheck, lint, and full frontend tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/components/Sidebar.tsx` | edit | Refine the layout, focus, and mobile drawer interaction after icon adoption. |
| `frontend/src/styles/common.ts` | edit | Replace hardcoded sidebar colors and dimensions with consistent theme-aware styles. |
| `frontend/src/components/ClientLayout.tsx` | edit | Refine responsive shell spacing while preserving fixed-sidebar and special-route behavior. |
| `frontend/src/components/PageHeader.tsx` | edit | Align shared title, description, and actions styling without changing props. |
| `frontend/src/__tests__/Sidebar.test.tsx` | edit | Verify keyboard focus and mobile open/close behavior. |
| `frontend/src/__tests__/ClientLayout.test.tsx` | edit | Verify viewport sizing, responsive layout, login, print, and transaction special cases. |

## Implementation plan
1. Add failing Sidebar tests for keyboard focus visibility, Escape/backdrop/navigation close behavior, and focus restoration.
2. Refine `styles/common.ts` to use semantic tokens for the sidebar, nav groups, active/hover/focus states, user profile, theme toggle, and logout control.
3. Update `Sidebar.tsx` to expose accessible mobile drawer semantics, close on Escape and navigation, and restore focus to the menu trigger; preserve existing labels and theme/auth actions.
4. Refine `ClientLayout.tsx` responsive spacing and preserve route-specific branches. Keep the existing `min-h-dvh` behavior and `lg:pl-64` desktop offset.
5. Refine `PageHeader.tsx` title/description/action hierarchy without changing its public props.
6. Run focused Sidebar and ClientLayout tests, `npx tsc --noEmit`, `npm run lint`, full `npx vitest run`, and visual review on desktop/mobile across five palettes and both modes.

## Progress log
- 2026-12-11 — User approved the Issue 0004 plan. This shell sub-issue follows 0019 to avoid overlapping Sidebar edits.
- 2026-12-11 — Dependencies 0003 and 0019 are Complete; moved to Implementing under the previously approved plan.
- 2026-12-11 — Added regression coverage for modal semantics, Escape/backdrop/navigation/close dismissal, focus trapping/restoration, responsive layout contracts, token-based focus/hover, and PageHeader hierarchy; confirmed the new behavior fails before implementation.
- 2026-12-11 — Implemented the accessible mobile drawer, semantic sidebar styling, responsive content sizing, and PageHeader hierarchy while preserving route and 256px desktop contracts.
- 2026-12-11 — Focused Sidebar/ClientLayout tests pass (21/21); TypeScript passes; lint reports 0 errors and 11 unrelated warnings; full Vitest passes (46 files, 285 tests). Visual review completed across five palettes, light/dark, desktop, and open mobile drawer. Awaiting user confirmation before moving to Complete.

## Proof of changes
All acceptance criteria are satisfied, pending user confirmation. Focused `Sidebar.test.tsx` and `ClientLayout.test.tsx`: 21 passed. `npx tsc --noEmit`: passed. `npm run lint`: 0 errors and 11 warnings in unrelated files. Full `npx vitest run --reporter=dot`: 46 files and 285 tests passed. Captured and reviewed desktop and open mobile drawer views across lime, indigo, paper, graphite, and amber palettes in light and dark modes; temporary screenshots were stored under `/tmp`. Hairline Sidebar MCP reference informed modal drawer semantics; the component itself was not installed.

## Notes / Decisions
- Keep fixed 256px desktop navigation and the existing mobile header/drawer. Use Hairline Sidebar only as a reference for modal drawer semantics and keyboard behavior; do not install it or add its resizing and collapse features.
- Keep navigation labels and route matching unchanged. The dynamic viewport test expectation was corrected in Issue 0003; this issue may extend that test only for the shell contracts listed above.
