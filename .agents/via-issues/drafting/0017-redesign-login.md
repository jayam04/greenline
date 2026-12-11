# 0017: Redesign login

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003

## Problem / Goal
The login route is an entry point to Greenline and uses a distinct layout from authenticated pages. It should feel part of the redesigned product while keeping authentication clear and reliable.

## Scope
- In scope: Login layout, branding, responsive behavior, and authentication state presentation.
- Out of scope: Auth provider configuration, identity flows, and access-control behavior.

## Acceptance criteria
- [ ] Login has clear hierarchy and works at mobile and desktop sizes.
- [ ] Existing authentication and redirect behavior are unchanged.
- [ ] Loading, failure, and unauthenticated states are accessible.
- [ ] Auth integration and login layout tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/login/page.tsx` | edit | Redesign the login route. |
| `frontend/src/components/AuthProvider.tsx` | edit | Align auth state presentation only if needed. |
| `frontend/src/components/ClientLayout.tsx` | edit | Preserve the distinct login shell. |
| `frontend/src/__tests__/Auth0Integration.test.tsx` | edit | Verify authentication flow behavior. |
| `frontend/src/__tests__/ClientLayout.test.tsx` | edit | Verify login layout treatment. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve Auth0 and local authentication behavior.
