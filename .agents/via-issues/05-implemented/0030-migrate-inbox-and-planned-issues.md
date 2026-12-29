# 0030: Migrate Inbox and Planned issues

**Status:** Implemented
**Created:** 2026-12-29   **Last updated:** 2026-12-29
**Parent issue:** 0028   **Sub-issues:** N/A
**Depends on:** 0029

## Problem / Goal
Existing Drafting and Planning records use old folders, status fields, and stale old-folder paths.

## Scope
- In scope: Move all Drafting records to `01-inbox`, Planning records to `02-planned`, map statuses, update stale phase paths in the moved issues, and refresh the index.
- Out of scope: Moving Implementing, Blocked, Complete, or Skipped records.

## Acceptance criteria
- [x] Every former Drafting issue is in `01-inbox` with Status Inbox.
- [x] Every former Planning issue is in `02-planned` with Status Planned.
- [x] No duplicate issue files remain in old folders.
- [x] References in migrated issues to phase folders use the new numbered names.
- [x] The index entries match the new locations/statuses.
## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `.agents/via-issues/drafting/0001-establish-issue-only-workflow.md → .agents/via-issues/01-inbox/0001-establish-issue-only-workflow.md` | edit | Move and update status and old folder references. |
| `.agents/via-issues/drafting/0002-redesign-greenline-frontend.md → .agents/via-issues/01-inbox/0002-redesign-greenline-frontend.md` | edit | Move and update status and child issue paths. |
| `.agents/via-issues/drafting/0006-redesign-investment-portfolio.md → .agents/via-issues/01-inbox/0006-redesign-investment-portfolio.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0007-redesign-investment-holdings.md → .agents/via-issues/01-inbox/0007-redesign-investment-holdings.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0008-redesign-investment-transactions.md → .agents/via-issues/01-inbox/0008-redesign-investment-transactions.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0009-redesign-investment-valuations.md → .agents/via-issues/01-inbox/0009-redesign-investment-valuations.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0010-redesign-investment-reconciliation.md → .agents/via-issues/01-inbox/0010-redesign-investment-reconciliation.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0011-redesign-cashflow-overview.md → .agents/via-issues/01-inbox/0011-redesign-cashflow-overview.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0012-redesign-cashflow-transactions.md → .agents/via-issues/01-inbox/0012-redesign-cashflow-transactions.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0013-redesign-bank-transactions.md → .agents/via-issues/01-inbox/0013-redesign-bank-transactions.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0014-redesign-categories.md → .agents/via-issues/01-inbox/0014-redesign-categories.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0015-redesign-account-management.md → .agents/via-issues/01-inbox/0015-redesign-account-management.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0016-redesign-settings.md → .agents/via-issues/01-inbox/0016-redesign-settings.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0017-redesign-login.md → .agents/via-issues/01-inbox/0017-redesign-login.md` | edit | Move and update status. |
| `.agents/via-issues/drafting/0018-redesign-print-transactions.md → .agents/via-issues/01-inbox/0018-redesign-print-transactions.md` | edit | Move and update status. |
| `.agents/via-issues/planning/0022-make-font-builds-independent-of-google-fonts.md → .agents/via-issues/02-planned/0022-make-font-builds-independent-of-google-fonts.md` | edit | Move and update status. |
| `.agents/via-issues/INDEX.md` | edit | Update phase and status rows. |
| `.agents/changelog.md` | edit | Record the issue migration. |

## Implementation plan
1. Move issues 0001, 0002, and 0006–0018 from Drafting to Inbox.
2. Move issue 0022 from Planning to Planned.
3. Update status fields and old phase-path references in 0001 and 0002.
4. Update index phase labels and dates.

## Progress log
- 2026-12-29 — User confirmed completion; agent moved the issue from Planned to Implemented and updated the index.
- 2026-12-29 — Corrected Issue 0001 and Issue 0002 wording and verified the child issue path. (agent).
- 2026-12-29 — Moved all Drafting and Planning records, converted status fields, updated stale issue path references, and refreshed the index (agent).
- 2026-12-29 — User approved the five-stage workflow plan and its approval gates; implementation authorized (agent).

## Proof of changes
31 issue files and index rows validate; all Inbox/Planned status mappings match; Issue 0002 links to the existing Issue 0003 file; changelog JSON parses; `git diff --check` passes.
Issue inventory validation passed: 31 unique issue files and 31 index rows; folder/status mappings match; no old phase folders remain. Changelog JSON validation passed and `git diff --check` passed. User confirmed completion; issue moved to Implemented.

## Notes / Decisions
Preserve issue numbers, titles, parents, dependencies, and all other issue content.
