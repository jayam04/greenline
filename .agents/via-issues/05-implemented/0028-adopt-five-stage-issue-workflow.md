# 0028: Adopt the five-stage issue workflow

**Status:** Implemented
**Created:** 2026-12-29   **Last updated:** 2026-12-29
**Parent issue:** N/A   **Sub-issues:** 0029, 0030, 0031
**Depends on:** N/A

## Problem / Goal
The current tracker uses six phases and a separate Implementing state. The user wants five ordered phases that support a planning PR followed by an implementation PR, with existing issues migrated and approval gates retained.

## Scope
- In scope: Coordinate the workflow rule, template, folder, status, and tracker migration through child issues.
- Out of scope: Application code or changes to issue acceptance criteria unrelated to this migration.

## Acceptance criteria
- [x] All child issues 0029–0031 are verified and Implemented.
- [x] The index contains every issue once and matches its folder/status.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `.agents/via-issues/INDEX.md` | edit | Track the parent and child issues and their final phase. |
| `.agents/changelog.md` | edit | Record the workflow migration. |

## Implementation plan
1. Complete the workflow rule and template update in Issue 0029.
2. Migrate Inbox and Planned records in Issue 0030.
3. Migrate Blocked, Skipped, and Implemented records in Issue 0031.
4. Verify the complete tracker and close this parent when all children are Implemented.

## Progress log
- 2026-12-29 — User confirmed completion; agent moved the issue from Planned to Implemented and updated the index.
- 2026-12-29 — Final issue-reference corrections passed validation; child issues remain Planned pending explicit completion confirmation. (agent).
- 2026-12-29 — Implemented and verified child issues 0029–0031; awaiting user completion confirmation (agent).
- 2026-12-29 — User approved the five-stage workflow plan and its approval gates; implementation authorized (agent).

## Proof of changes
31 issue files and index rows validate; required skill gates are present; changelog JSON parses; `git diff --check` passes.
Children 0029–0031 are Implemented. All 31 issue files match their folder/status and index entries; changelog JSON parses and `git diff --check` passes.

## Notes / Decisions
Explicit user approval remains required. PR review/merge does not replace approval. Planned issues authorize code only after the user explicitly approves the completed plan.
