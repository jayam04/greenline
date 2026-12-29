# 0004: Redesign app shell and navigation with Hairline icons

**Status:** Blocked
**Created:** 2026-12-11   **Last updated:** 2026-12-29  
**Parent issue:** 0002   **Sub-issues:** 0019, 0020  
**Depends on:** 0003

## Problem / Goal
The shared sidebar and page layout establish navigation and content hierarchy across the application. Redesigning them consistently and using Hairline icons will provide a coherent frame for all routes.

## Scope
- In scope: Responsive navigation, active-route treatment, shared page header, theme-aware sidebar styling, and Hairline icon adoption for the app shell.
- Out of scope: Route-specific page redesigns, new navigation destinations, collapsible/resizable navigation features, and changes to authentication behavior.

## Acceptance criteria
- [ ] The shared shell is consistent with the approved design foundation on desktop and mobile.
- [ ] Navigation destinations and active-route behavior remain unchanged.
- [ ] Shell icons use the exact Hairline icons found through Hairline UI MCP.
- [ ] Keyboard focus, accessible names, theme modes, and mobile menu behavior are verified.
- [ ] Child issues 0019 and 0020 are Implemented.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| N/A | N/A | This parent tracks its approved child issues; implementation files are listed in 0019 and 0020. |

## Implementation plan
1. Implement Issue 0019 to add and adopt the approved Hairline icon modules.
2. Implement Issue 0020 to refine the responsive shell, theme-aware sidebar styling, and page header.
3. Verify both child issues and mark this parent Implemented after both are Implemented.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.
- 2026-12-11 — User approved the Issue 0004 plan. Split icon adoption and shell refinement into two sequential sub-issues to keep each change set reviewable.
- 2026-12-11 — Moved to Blocked until dependency 0003 is Complete; no Issue 0004 code changes are authorized before then.

## Proof of changes
No implementation files changed for this parent issue. Planning and tracker validation are recorded in the changelog.

## Notes / Decisions
- Keep the fixed 256px desktop sidebar and existing mobile header/drawer. Refine styling, focus visibility, and keyboard behavior without adding a collapsible rail or resize behavior.
- Hairline MCP mapped all current sidebar icons and its Sidebar reference was inspected. Use Hairline icon modules, not the Hairline Sidebar component; the component adds workspace, resize, and collapse features outside this issue's scope.
- The 17 matched icons are home, pie-chart, briefcase, receipt, scale, alert, arrow-left-right, list, tags, landmark, settings, log-out, sun, moon, laptop, menu, and x. The official registry generates one shared icon helper.
- Dependency loop resolution: the user approved adding `ClientLayout.test.tsx` to Issue 0003; the stale assertion is now fixed there. Issue 0004 remains blocked only until Issue 0003 receives completion confirmation and moves to Implemented.
