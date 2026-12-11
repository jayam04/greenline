# 0020: Redesign the shared app shell

**Status:** Implementing  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0004   **Sub-issues:** N/A  
**Depends on:** 0003, 0019

## Problem / Goal
The custom Greenline sidebar duplicates responsive navigation and drawer behavior that Hairline UI provides. Integrating Hairline Sidebar will use the shared design system while retaining Greenline routes, authentication, theme settings, and route-specific layout behavior.

## Scope
- In scope: Install and integrate Hairline Sidebar, add a static Greenline brand header slot, configure existing routes and account actions, preserve fixed 256px desktop navigation, refine the responsive app frame, and retain the shared page header styling.
- Out of scope: New routes, changing labels/destinations, enabling sidebar collapse/resizing/shortcut behavior, workspace switching, authentication changes, or route-specific page redesigns.

## Acceptance criteria
- [ ] Hairline Sidebar is installed using its registry and wraps the shared application frame.
- [ ] The sidebar shows the static Greenline brand, retains all current route destinations and exact-path active behavior, and remains 256px wide on desktop without collapse/resize controls.
- [ ] Settings remains in navigation; light/dark/system theme choices and logout remain available from the Hairline account menu, with both Auth0 and local logout paths preserved.
- [ ] The Hairline mobile drawer opens from the app header and closes accessibly on Escape, scrim, and navigation; focus restoration and page inert behavior work.
- [ ] Login and print routes bypass the sidebar, and the cashflow transactions route retains its bounded dynamic-viewport layout.
- [ ] PageHeader retains its existing props and responsive title/description/actions hierarchy.
- [ ] Focused shell tests, typecheck, lint, full frontend tests, and visual review across five palettes and both modes pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/components/hairline-sidebar.tsx` | rename from `sidebar.tsx` | Give the Hairline component a case-safe module path to avoid colliding with Greenline `Sidebar.tsx`; retain the static header slot and built-in drawer semantics. |
| `frontend/src/components/avatar.tsx` | add | Hairline Sidebar account avatar dependency. |
| `frontend/src/components/number-roll.tsx` | add | Hairline Sidebar badge/avatar animation dependency. |
| `frontend/src/components/dropdown-menu.tsx` | add | Hairline Sidebar account menu implementation. |
| `frontend/src/components/floating.ts` | add | Hairline dropdown positioning and dismissal dependency. |
| `frontend/src/components/menu-list.tsx` | add | Hairline account menu item rendering. |
| `frontend/src/components/text-morph.tsx` | add | Hairline Sidebar label animation dependency. |
| `frontend/src/components/modal.tsx` | add | Hairline Sidebar mobile modal helpers. |
| `frontend/src/components/ui-interaction-motion.ts` | add | Hairline Sidebar shared motion helpers. |
| `frontend/src/app/globals.css` | edit | Include registry-provided keyframe styles. |
| `frontend/components.json` | edit | Register the Hairline shadcn registry. |
| `frontend/src/components/Sidebar.tsx` | edit | Adapt Greenline route, brand, theme, Settings, profile, and logout configuration to Hairline Sidebar. |
| `frontend/src/styles/common.ts` | edit | Remove obsolete custom sidebar styles. |
| `frontend/src/components/ClientLayout.tsx` | edit | Compose Hairline Sidebar and mobile trigger while preserving route exceptions. |
| `frontend/src/components/PageHeader.tsx` | edit | Retain and verify the approved shared header hierarchy. |
| `frontend/src/__tests__/Sidebar.test.tsx` | edit | Verify Hairline navigation, active route, account actions, desktop contract, and mobile drawer behavior. |
| `frontend/src/__tests__/Auth0Integration.test.tsx` | edit | Verify authenticated avatar and logout using the Hairline account menu. |
| `frontend/src/__tests__/SidebarThemeStylex.test.tsx` | edit | Update legacy shell markup assertions for the Hairline frame and responsive header. |
| `frontend/src/__tests__/ClientLayout.test.tsx` | edit | Verify mobile trigger and login, print, and cashflow transaction layout contracts. |
| `.agents/changelog.md` | edit | Record the implementation and verification metadata required by repository guidelines. |

## Implementation plan
1. Update Sidebar and ClientLayout tests first for Hairline route/active behavior, fixed desktop width, static brand, theme/account actions, mobile drawer close/focus behavior, and route-specific layout; run them to confirm the new integration assertions fail.
2. Run the exact registry command `npx shadcn@latest add @hairline/sidebar`; inspect its generated source and CSS. Keep all generated files within this approved list and do not add npm dependencies because React, Tailwind v4, and lucide-react are already installed.
3. Add an optional static header slot to the generated Hairline Sidebar so Greenline remains branded without presenting a fake workspace selector. Use Hairline's built-in dialog/drawer, trigger, scrim, focus handling, and inert content behavior.
4. Adapt the Greenline wrapper to supply route sections, Hairline icons, Next.js Link, current pathname, user profile, Settings footer item, and account-menu theme/logout actions. Set width to 256, keep collapsed false, and disable resize and shortcut features.
5. Compose the sidebar and mobile SidebarTrigger in ClientLayout. Keep login and print outside the frame and preserve the cashflow transaction `lg:h-dvh`, `lg:min-h-0`, and overflow behavior. Remove obsolete custom sidebar styles; retain PageHeader's existing public API and responsive hierarchy.
6. Rename the registry Sidebar module to a case-safe path, update its consumers, and revise the existing Auth0 and theme/sidebar integration assertions for Hairline’s account menu and frame.
7. Run focused shell tests, `npx tsc --noEmit`, `npm run lint`, full `npx vitest run`, and visual review on desktop/mobile across five palettes and both modes.

## Progress log
- 2026-12-11 — User approved the Issue 0004 plan. This shell sub-issue follows 0019 to avoid overlapping Sidebar edits.
- 2026-12-11 — Dependencies 0003 and 0019 are Complete; moved to Implementing under the previously approved plan.
- 2026-12-11 — Added regression coverage for modal semantics, Escape/backdrop/navigation/close dismissal, focus trapping/restoration, responsive layout contracts, token-based focus/hover, and PageHeader hierarchy; confirmed the new behavior fails before implementation.
- 2026-12-11 — Implemented the accessible mobile drawer, semantic sidebar styling, responsive content sizing, and PageHeader hierarchy while preserving route and 256px desktop contracts.
- 2026-12-11 — The custom sidebar implementation passed focused/full tests and visual review. Its mobile drawer code is superseded by the user-requested Hairline Sidebar integration; the route/layout and PageHeader refinements remain part of this issue.
- 2026-12-11 — User approved the revised Hairline Sidebar integration plan. Issue scope and file list expanded before implementation.
- 2026-12-11 — Installed Hairline Sidebar and integrated route, account, and responsive shell behavior; focused suite passed (11 tests). Lint passed with 11 existing warnings. Full suite exposed four legacy sidebar/auth assertions, and typecheck exposed a case-only Sidebar module collision. Requested an issue file-list amendment before proceeding with the required module rename and affected legacy test updates.
- 2026-12-11 — User approved adding a case-safe Hairline module rename and the affected Auth0/sidebar-theme tests to this issue; updating the approved file list before those changes.
- 2026-12-11 — Renamed the Hairline component to `hairline-sidebar.tsx` and updated its consumers. Updated Auth0 avatar/logout and shared-shell integration assertions; focused tests passed (28 tests), full Vitest passed (46 files / 275 tests), TypeScript passed, and lint passed with 11 existing warnings. Visual review could not run because no browser connection is available; `npm run build` remained at optimized-build startup without output and was interrupted. Issue remains Implementing pending visual review and user confirmation.
- 2026-12-11 — Made the desktop sidebar sticky at the top and viewport height so it stays full-height while the page scrolls. Added a failing-first class assertion; focused shell tests passed (11), full Vitest passed (46 files / 275 tests), TypeScript passed, and lint exited 0 with 11 existing warnings.

## Proof of changes
The desktop sidebar now uses sticky positioning at the top with viewport height. Focused shell tests passed (11 tests), full Vitest passed (46 files / 275 tests), TypeScript passed, and lint exited 0 with 11 existing warnings. Earlier auth/theme integration coverage also passed (28 tests). Visual review remains pending because no browser connection was available. A local `npm run build` attempt stalled at optimized-build startup without further output and was interrupted; the user-provided TS1149 type error is resolved.

## Notes / Decisions
- Use Hairline Sidebar from the registry via `npx shadcn@latest add @hairline/sidebar`; preserve the Hairline license headers and record the registry files in this issue.
- Keep Greenline's static brand in a small header slot added to the local registry component. Do not model Greenline as a workspace.
- Preserve the existing fixed 256px desktop panel and disable collapse, resizing, and keyboard shortcuts. Hairline's responsive mobile drawer remains enabled.
- Keep Settings in navigation. Put light/dark/system checkable menu choices and the existing Auth0/local logout action in the Hairline account menu.
- Hairline's dropdown menu is installed as `frontend/src/components/dropdown-menu.tsx`; it does not overwrite Greenline's existing `components/ui/dropdown-menu.tsx`.
- `lucide-react` is already installed. No package manifest or lockfile change is expected from the registry install.
- User explicitly requested the Hairline component after the original shell implementation was ready for review; that implementation's custom drawer and sidebar styling are superseded by this approved scope update.
- The registry filename `sidebar.tsx` conflicts with Greenline `Sidebar.tsx` under TypeScript casing checks; the registry file is renamed to `hairline-sidebar.tsx`, with affected consumers and legacy integration tests included in the approved file list.
