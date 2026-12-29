# 0024: Add a consistent Greenline environment CLI

**Status:** Implementing
**Created:** 2026-12-29   **Last updated:** 2026-12-29
**Parent issue:** 0023   **Sub-issues:** N/A
**Depends on:** N/A

## Problem / Goal
Compose environment, database, auth, profiles, and secrets currently rely on inconsistent environment variables and commands. Provide one root command with consistent flags and local defaults.

## Scope
- In scope: Add `./greenline up|build|down` with `--env dev|prod`, `--db local|cloud`, and `--auth local|auth0`; defaults dev/local/local; map to existing `ENV`/`DB_TARGET`; load ignored `.env.cloud` for cloud/Auth0; local and cloud env examples; preserve volumes on down.
- Out of scope: Auth UI and broad documentation changes.

## Acceptance criteria
- [x] Defaults select dev, local DB, local auth.
- [x] Commands accept validated consistent flags.
- [x] Cloud DB/Auth0 loads `.env.cloud` and reports a clear error if absent for up/build.
- [x] Compose profiles are explicit and deterministic.
- [x] Down preserves volumes.
- [x] Automated tests cover defaults, flags, errors, and Compose mapping.
## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `greenline` | add | Root CLI entry point and parser. |
| `scripts/test_greenline_cli.sh` | add | Exercise CLI with a fake Docker executable. |
| `docker-compose.yml` | edit | Safe defaults and auth mode env mapping. |
| `.gitignore` | edit | Ignore cloud secrets. |
| `.env.example` | edit | Document local defaults. |
| `.env.cloud.example` | add | Cloud/Auth0 settings template. |
| `frontend/src/__tests__/composeModes.test.ts` | edit | Assert CLI-backed Compose contracts. |
| `.agents/changelog.md` | edit | Required changelog record. |

## Implementation plan
1. Add and run failing CLI tests for defaults, mode flags, profiles, env files, errors, and down.
2. Update Compose mappings and defaults.
3. Implement `./greenline`.
4. Add local/cloud examples and ignore secrets.
5. Run CLI tests and Compose assertions.

## Progress log
- 2026-12-29 — Added the CLI, explicit profile/environment mapping, cloud env-file handling, and local/cloud examples; CLI and Compose checks pass (agent).
- 2026-12-29 — Plan approved by user; issue moved to Implementing by agent.

## Proof of changes
Verification: `scripts/test_greenline_cli.sh`; `npx vitest run src/__tests__/composeModes.test.ts`; `docker compose config -q`; `docker compose --env-file .env.cloud.example --profile prod config -q`. All passed. Full frontend suite: `npm test -- --run` (46 files, 280 tests passed). `npm run lint` passed with 0 errors and 11 warnings in existing files. `git diff --check` passed. Awaiting user completion confirmation before moving the issue to Complete.

## Notes / Decisions
Approved plan: one CLI, consistent flags, local password auth defaults, separate ignored `.env.cloud`.
