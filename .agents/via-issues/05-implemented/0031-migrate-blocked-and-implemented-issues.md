# 0031: Migrate Blocked and Implemented issues

**Status:** Implemented
**Created:** 2026-12-29   **Last updated:** 2026-12-29
**Parent issue:** 0028   **Sub-issues:** N/A
**Depends on:** 0029

## Problem / Goal
Existing Implementing, Blocked, and Complete records need to map to the five-stage workflow without losing progress or proof.

## Scope
- In scope: Move current Implementing records to `02-planned`, Blocked records to `03-blocked`, Complete records to `05-implemented`, map status fields, update stale old-folder references, refresh index, and preserve skipped folder.
- Out of scope: Changing issue scope, acceptance criteria, or implementation proof.

## Acceptance criteria
- [x] All former Implementing issues are in `02-planned` with Status Planned.
- [x] All Blocked issues are in `03-blocked` with Status Blocked.
- [x] All Complete issues are in `05-implemented` with Status Implemented.
- [x] The empty `04-skipped` folder is preserved with `.gitkeep`.
- [x] No duplicate issue files remain in old folders.
- [x] The index and moved issue contents match.
## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `.agents/via-issues/implementing/0020-redesign-shared-app-shell.md → .agents/via-issues/02-planned/0020-redesign-shared-app-shell.md` | edit | Move and update status and current dependency references. |
| `.agents/via-issues/implementing/0021-create-cashflow-from-selected-bank-transactions.md → .agents/via-issues/02-planned/0021-create-cashflow-from-selected-bank-transactions.md` | edit | Move and update status and current dependency references. |
| `.agents/via-issues/implementing/0023-simplify-docker-compose-environment-workflow.md → .agents/via-issues/02-planned/0023-simplify-docker-compose-environment-workflow.md` | edit | Move and update status. |
| `.agents/via-issues/implementing/0024-add-a-consistent-greenline-environment-cli.md → .agents/via-issues/02-planned/0024-add-a-consistent-greenline-environment-cli.md` | edit | Move and update status. |
| `.agents/via-issues/implementing/0025-support-explicit-local-and-auth0-login-modes.md → .agents/via-issues/02-planned/0025-support-explicit-local-and-auth0-login-modes.md` | edit | Move and update status. |
| `.agents/via-issues/implementing/0026-document-the-greenline-environment-cli.md → .agents/via-issues/02-planned/0026-document-the-greenline-environment-cli.md` | edit | Move and update status. |
| `.agents/via-issues/blocked/0004-redesign-app-shell-hairline-icons.md → .agents/via-issues/03-blocked/0004-redesign-app-shell-hairline-icons.md` | edit | Move, retain the blocked reason, and update child completion references. |
| `.agents/via-issues/blocked/0005-redesign-overview-dashboard.md → .agents/via-issues/03-blocked/0005-redesign-overview-dashboard.md` | edit | Move, retain the blocked reason, and update child completion references. |
| `.agents/via-issues/complete/0003-refine-shared-design-tokens-and-core-controls.md → .agents/via-issues/05-implemented/0003-refine-shared-design-tokens-and-core-controls.md` | edit | Move and update status. |
| `.agents/via-issues/complete/0019-adopt-hairline-icons-in-sidebar.md → .agents/via-issues/05-implemented/0019-adopt-hairline-icons-in-sidebar.md` | edit | Move and update status. |
| `.agents/via-issues/complete/0027-stabilize-oracle-bank-migration.md → .agents/via-issues/05-implemented/0027-stabilize-oracle-bank-migration.md` | edit | Move, update status, and update stale path. |
| `.agents/via-issues/INDEX.md` | edit | Update phase and status rows. |
| `.agents/via-issues/implementing/.gitkeep` | delete | Remove old phase folder marker. |
| `.agents/via-issues/blocked/.gitkeep` | delete | Remove old phase folder marker. |
| `.agents/via-issues/complete/.gitkeep` | delete | Remove old phase folder marker. |
| `.agents/via-issues/planning/.gitkeep` | delete | Remove old phase folder marker. |
| `.agents/via-issues/skipped/.gitkeep` | delete | Remove old phase folder marker. |
| `.agents/via-issues/04-skipped/.gitkeep` | add | Preserve the empty new Skipped folder. |
| `.agents/changelog.md` | edit | Record the issue migration. |

## Implementation plan
1. Move issues 0020, 0021, and 0023–0026 from Implementing to Planned.
2. Move issues 0004 and 0005 to Blocked and issues 0003, 0019, and 0027 to Implemented.
3. Preserve historical progress-log wording and proof; update current dependency/status references and Status fields.
4. Remove old folder markers and preserve the empty Skipped folder.
5. Refresh index phase/status labels and validate one file per issue.

## Progress log
- 2026-12-29 — User confirmed completion; agent moved the issue from Planned to Implemented and updated the index.
- 2026-12-29 — Corrected Issue 0005 current dependency wording and verified the Blocked/Implemented mappings. (agent).
- 2026-12-29 — Moved Implementing, Blocked, and Complete records to the new folders, converted statuses, preserved blocked reasons and history, and retained an empty Skipped folder (agent).
- 2026-12-29 — User approved the five-stage workflow plan and its approval gates; implementation authorized (agent).

## Proof of changes
31 issue files and index rows validate; all Blocked/Implemented status mappings match; changelog JSON parses; `git diff --check` passes.
Issue inventory validation passed: 31 unique issue files and 31 index rows; folder/status mappings match; no old phase folders remain. Changelog JSON validation passed and `git diff --check` passed. User confirmed completion; issue moved to Implemented.

## Notes / Decisions
No issues currently use Skipped; preserve the new folder with `.gitkeep`. Do not rewrite historical changelog paths.
