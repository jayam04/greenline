# 0004: Redesign app shell and navigation with Hairline icons

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003

## Problem / Goal
The shared sidebar and page layout establish navigation and content hierarchy across the application. Redesigning them consistently and using Hairline icons will provide a coherent frame for all routes.

## Scope
- In scope: Responsive navigation, active-route treatment, shared page header, and Hairline icon adoption for the app shell.
- Out of scope: Route-specific page redesigns and changes to authentication or navigation destinations.

## Acceptance criteria
- [ ] The shared shell is consistent with the approved design foundation on desktop and mobile.
- [ ] Navigation destinations and active-route behavior remain unchanged.
- [ ] Shell icons use Hairline icons sourced through the Hairline UI MCP server.
- [ ] Keyboard focus, accessible names, theme modes, and mobile menu behavior are verified.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/components/Sidebar.tsx` | edit | Redesign navigation and its icon usage. |
| `frontend/src/components/ClientLayout.tsx` | edit | Apply the shared responsive layout. |
| `frontend/src/components/PageHeader.tsx` | edit | Align page titles and actions with the new shell. |
| `frontend/src/__tests__/Sidebar.test.tsx` | edit | Verify navigation behavior and accessibility. |
| `frontend/src/__tests__/ClientLayout.test.tsx` | edit | Verify shared and special-route layouts. |

## Implementation plan
1. Filled in during Planning after the Hairline UI MCP server is available.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- The Hairline UI MCP server was not exposed in the issue-drafting session. Keep this issue in Drafting until MCP access is available and the exact generated icon files are listed and approved. Do not silently substitute another icon set or CLI workflow.
