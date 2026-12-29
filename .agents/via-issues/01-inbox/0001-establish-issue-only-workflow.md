# 0001: Establish issue-only workflow

**Status:** Inbox
**Created:** 2026-12-11   **Last updated:** 2026-12-29  
**Parent issue:** N/A   **Sub-issues:** N/A  
**Depends on:** N/A

## Problem / Goal
Agents currently have no shared issue lifecycle that gates repository changes.
This workflow records requests, plans, approvals, implementation scope, and
verification so code changes happen only under an explicitly approved issue in
the Planned phase after explicit approval of its implementation plan.

## Scope
- In scope: Add the `via-issues-only` skill, its issue template, five numbered phase folders,
  index, and this initial example issue.
- Out of scope: Automating issue validation or changing application code.

## Acceptance criteria
- [ ] The skill documents issue-only enforcement, all five phases, and the session-start check.
- [ ] The tracker contains the five numbered phase folders, template, index, and this example issue.
- [ ] The index records this issue and its current status.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `.agents/skills/via-issues-only/SKILL.md` | add | Define the issue-only workflow for agents. |
| `.agents/via-issues/INDEX.md` | add | Track issues and their current phases. |
| `.agents/via-issues/TEMPLATE.md` | add | Provide the required issue structure. |
| `.agents/via-issues/01-inbox/0001-establish-issue-only-workflow.md` | add | Seed the tracker with a filled-in example. |
| `.agents/via-issues/01-inbox/.gitkeep` | add | Keep the Inbox phase represented in the tracker. |
| `.agents/via-issues/02-planned/.gitkeep` | add | Keep the Planned phase represented in the tracker. |
| `.agents/via-issues/03-blocked/.gitkeep` | add | Keep the Blocked phase represented in the tracker. |
| `.agents/via-issues/05-implemented/.gitkeep` | add | Keep the Implemented phase represented in the tracker. |
| `.agents/via-issues/04-skipped/.gitkeep` | add | Preserve the empty Skipped folder in Git. |
| `.agents/changelog.md` | edit | Record this repository change per project policy. |

## Implementation plan
1. Add the skill and define its trigger, lifecycle, approvals, scope limits, and phase responsibilities.
2. Add the tracker index, template, phase directory placeholders, and this example issue.
3. Record the change in the repository changelog and verify the issue/template structure and changelog metadata.

## Progress log
- 2026-12-11 — User approved the implementation plan; agent created the initial skill and tracker files.
- 2026-12-11 — Agent verified the five numbered phase folders, template headings, issue/index consistency, changelog metadata, and whitespace.

## Proof of changes
Pending verification.

## Notes / Decisions
- This initial example remains in Inbox to demonstrate the request and approval gate. Future changes to the skill or workflow must use an approved issue.
