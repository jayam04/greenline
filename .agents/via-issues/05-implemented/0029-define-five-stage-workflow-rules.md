# 0029: Define five-stage workflow rules

**Status:** Implemented
**Created:** 2026-12-29   **Last updated:** 2026-12-29
**Parent issue:** 0028   **Sub-issues:** N/A
**Depends on:** N/A

## Problem / Goal
The skill and template describe Drafting, Planning, Implementing, Blocked, Complete, and Skipped. They need a single consistent five-stage vocabulary and clear PR/approval behavior.

## Scope
- In scope: Update the existing skill and issue template to define the numbered folders, statuses, transitions, explicit approvals, and code authorization.
- Out of scope: Moving existing issue records.

## Acceptance criteria
- [x] The skill names exactly `01-inbox`, `02-planned`, `03-blocked`, `04-skipped`, and `05-implemented`.
- [x] Status values match folder names: Inbox, Planned, Blocked, Skipped, Implemented.
- [x] Inbox-to-Planned requires explicit issue approval and a completed plan PR.
- [x] Planned authorizes code changes only after explicit plan approval; implementation PR moves the issue to Implemented after verification.
- [x] Session-start guidance checks `02-planned` and `03-blocked`.
- [x] The issue template retains all required sections and uses the new status vocabulary.
## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `.agents/skills/via-issues-only/SKILL.md` | edit | Define the numbered workflow and approval rules. |
| `.agents/via-issues/TEMPLATE.md` | edit | Replace old status vocabulary with the five statuses. |
| `.agents/changelog.md` | edit | Record the workflow rule and template update. |

## Implementation plan
1. Rewrite session-start guidance and phase responsibilities for the five folders.
2. Document explicit approvals: approve the issue before planning; approve the plan before code changes.
3. Define PR boundaries and transition requirements, including file-list enforcement while Planned.
4. Update the template status choices and verify no old phase guidance remains in the skill/template.

## Progress log
- 2026-12-29 — User confirmed completion; agent moved the issue from Planned to Implemented and updated the index.
- 2026-12-29 — Replaced six-phase guidance with the five numbered folders and explicit approval/PR gates; updated template statuses (agent).
- 2026-12-29 — User approved the five-stage workflow plan and its approval gates; implementation authorized (agent).

## Proof of changes
Static workflow assertion passed: all five folder names, explicit approvals, PR transition rules, and template status choices are present. No code tests apply to this documentation-only issue. Changelog JSON validation passed and `git diff --check` passed. User confirmed completion; issue moved to Implemented.

## Notes / Decisions
The skill remains named `via-issues-only`; “via-skills-only” in the request refers to the existing skill. PRs package work but do not replace explicit user approval.
