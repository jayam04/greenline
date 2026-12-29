---
name: via-issues-only
description: >-
  Requires repository work to be tracked through approved issues. Activate at
  the start of every Greenline task involving repository changes, and whenever
  a user requests a code change, workflow change, or skill change.
---

# Via Issues Only

Every agent working in Greenline must use `.agents/via-issues/`. No code file
may be created, edited, or deleted unless an approved issue in `02-planned/`
lists that file and its implementation plan has explicit user approval. The
issue remains Planned while implementation is underway. Workflow and skill
changes also require an approved Planned issue.

## Start of each session

Check `.agents/via-issues/02-planned/` and `.agents/via-issues/03-blocked/`.
Briefly tell the user which issues are planned/in progress or blocked, and read
the relevant issue before work. If neither folder has issues, say so.

## Folders, statuses, and transitions

- `01-inbox/` — Status `Inbox`; issue request is being drafted and has not been
  approved for planning.
- `02-planned/` — Status `Planned`; issue and implementation plan are approved.
  Code changes are authorized only when the issue lists the files and the
  Progress log records explicit user approval of the plan.
- `03-blocked/` — Status `Blocked`; waiting on a dependency, decision, or input.
- `04-skipped/` — Status `Skipped`; rejected, abandoned, or superseded. Keep
  the reason in Notes / Decisions.
- `05-implemented/` — Status `Implemented`; acceptance criteria are verified,
  proof is recorded, and the user confirmed completion.

Keep each issue in exactly one folder. Moving an issue means moving its file,
updating Status and Last updated, and updating INDEX.md in the same PR. Never
keep duplicate copies. A planned issue can be moved to Blocked while waiting;
move it back to Planned once unblocked and record the reason and approval.

## PR and approval workflow

1. **Inbox to Planned PR:** Draft the issue in Inbox. Get explicit user approval
   of the issue before writing the plan. Inspect the repository, complete Files
   to change and Implementation plan, and identify risks. Get explicit user
   approval of the completed plan before moving the issue to Planned in the
   planning PR. PR review or merge alone is not approval.
2. **Planned to Implemented PR:** Only after plan approval, make changes limited
   to the issue's Files to change. Keep the issue Planned during implementation.
   If another file is needed, stop and get explicit approval for an issue update
   or new issue before touching it. Run appropriate checks, record progress and
   proof, and tick acceptance criteria. Ask the user to confirm completion;
   after confirmation, move the issue to Implemented in the implementation PR.
3. If the user rejects the issue or asks to bypass the workflow, do not
   implement. Remind them this repository uses their issue-only workflow and
   offer to revise the issue.

## Issue records and sizing

- Name files `<four-digit-number>-<short-kebab-description>.md`. Numbers are
  never reused. The next number is one higher than the highest number found
  anywhere under `.agents/via-issues/`.
- Sub-issues have their own number and reference their parent. The parent tracks
  its sub-issues and becomes Implemented only when all children are Implemented.
- Keep INDEX.md current whenever an issue is created or moves. Its table records
  issue number, title, status, parent issue, and last-updated date.
- Use TEMPLATE.md for every issue. Keep all sections; use N/A where needed.
- Keep issues small and coherent, targeting 4–5 changed files. Around 20 files
  is a soft ceiling. Split larger or unrelated work before planning.

## Non-negotiable enforcement

1. Before changing any code file, identify the Planned issue that covers it and
   confirm its plan approval is recorded. If none exists, stop.
2. Touch only files listed in that issue's Files to change. Scope additions
   require explicit user approval before the extra file is touched.
3. For a code request without an issue, do not change code. Draft the full issue
   in Inbox and ask the user to approve, suggest edits, or reject it.
4. Silence and unrelated replies are not approval. Only explicit user approval
   counts.
5. Allowed without a Planned issue: reading/searching, read-only commands,
   answering questions, and creating or editing files inside `.agents/via-issues/`
   while drafting or maintaining the tracker.
6. Changes to this skill or the issue workflow require a Planned issue too.

## Blocked and Skipped

For Blocked, record what is needed and what will unblock the issue. For Skipped,
record why it was rejected, abandoned, or superseded. Update the index on every
transition.
