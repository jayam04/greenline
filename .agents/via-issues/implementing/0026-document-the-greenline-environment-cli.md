# 0026: Document the Greenline environment CLI

**Status:** Implementing
**Created:** 2026-12-29   **Last updated:** 2026-12-29
**Parent issue:** 0023   **Sub-issues:** 0024, 0025
**Depends on:** 0024, 0025

## Problem / Goal
Developers need a consistent, discoverable way to select environment, database, and authentication modes without mixing shell variables and Compose arguments.

## Scope
- In scope: Update primary README and existing auth/Compose guidance for `./greenline`, local defaults, cloud secrets, and options.
- Out of scope: CLI behavior or application auth changes.

## Acceptance criteria
- [x] Examples use the root `./greenline` interface.
- [x] Local defaults and cloud/Auth0 setup are explained.
- [x] Build, up, and down use consistent flags.
## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `README.md` | edit | Document setup and daily commands. |
| `docs/chatgpt-mcp-auth.md` | edit | Align auth setup with Auth0 opt-in. |
| `docs/index.html` | edit | Update deployment guidance. |
| `docs/prompts/generate_tests_and_ci.md` | edit | Update contributor workflow examples. |
| `.agents/changelog.md` | edit | Required changelog record. |

## Implementation plan
1. Replace stale Compose examples with `./greenline` commands.
2. Explain local defaults and `.env.cloud` setup.
3. Review for obsolete profile and ENV/DB_TARGET guidance.

## Progress log
- 2026-12-29 — Replaced Compose setup examples with the root CLI and documented local defaults and cloud/Auth0 opt-in (agent).
- 2026-12-29 — Plan approved by user; issue moved to Implementing by agent.

## Proof of changes
Verification: searched the scoped docs for stale `docker compose`, `COMPOSE_PROFILES`, `ENV=prod`, and `DB_TARGET=cloud` command examples; none remain. `git diff --check` passed. Full frontend suite: `npm test -- --run` (46 files, 280 tests passed). `npm run lint` passed with 0 errors and 11 warnings in existing files. `git diff --check` passed. Awaiting user completion confirmation before moving the issue to Complete.

## Notes / Decisions
Depends on Issues 0024 and 0025.
