# 0025: Support explicit local and Auth0 login modes

**Status:** Implementing
**Created:** 2026-12-29   **Last updated:** 2026-12-29
**Parent issue:** 0023   **Sub-issues:** 0024
**Depends on:** 0024

## Problem / Goal
Auth0 currently initializes based on credentials and does not consistently honor the selected auth mode. Local default should expose password login only; Auth0 should require opt-in.

## Scope
- In scope: Gate Auth0 provider and login controls on `NEXT_PUBLIC_AUTH0_ENABLED`; default false; preserve password login.
- Out of scope: Backend auth or account provisioning changes.

## Acceptance criteria
- [x] Auth0 disabled means no provider initialization and password login is shown.
- [x] Auth0 enabled with credentials makes Auth0 login available.
- [x] Password login remains available.
- [x] Tests cover both modes.
## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/components/AuthProvider.tsx` | edit | Gate Auth0 provider. |
| `frontend/src/app/login/page.tsx` | edit | Conditionally render Auth0 login. |
| `frontend/src/__tests__/Auth0Integration.test.tsx` | edit | Test both modes. |
| `frontend/Dockerfile` | edit | Default frontend auth mode to local. |
| `.agents/changelog.md` | edit | Required changelog record. |

## Implementation plan
1. Add tests for disabled and enabled modes and confirm failure.
2. Gate Auth0 provider and controls.
3. Set local password auth as Docker build default.
4. Run auth tests and type checking.

## Progress log
- 2026-12-29 — Gated Auth0 provider and login controls behind explicit opt-in; local password login remains available; mode tests pass (agent).
- 2026-12-29 — Plan approved by user; issue moved to Implementing by agent.

## Proof of changes
Verification: `npx vitest run src/__tests__/Auth0Integration.test.tsx`; `npx tsc --noEmit`. Passed. Full frontend suite: `npm test -- --run` (46 files, 280 tests passed). `npm run lint` passed with 0 errors and 11 warnings in existing files. `git diff --check` passed. Awaiting user completion confirmation before moving the issue to Complete.

## Notes / Decisions
Auth mode mapping depends on Issue 0024.
