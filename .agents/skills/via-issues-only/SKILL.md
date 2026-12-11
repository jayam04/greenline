---
name: via-issues-only
description: >-
  Requires repository work to be tracked through approved issues. Activate at
  the start of every Greenline task involving repository changes, and whenever
  a user requests a code change, workflow change, or skill change.
---

# Via Issues Only

Every agent working in Greenline must use the issue workflow in
`.agents/via-issues/`. No code file may be created, edited, or deleted unless an
approved issue covering that file is in the Implementing phase. Changes to this
skill or the issue workflow itself also require an issue. The only issue-free
changes are those explicitly allowed in the enforcement rules below.

## Start of each session

Check `.agents/via-issues/implementing/` and `.agents/via-issues/blocked/` and
briefly tell the user which issues are in progress or blocked. Read the relevant
issue before doing work. If neither folder has issues, say that there are no
active or blocked issues.

## Issue files and index

- Keep issues in exactly one phase folder. Moving an issue means moving its file
  and changing its Status field; never keep duplicate copies.
- Name files `<four-digit-number>-<short-kebab-description>.md`. Numbers are
  never reused. Assign the next number by finding the highest issue number
  anywhere under `.agents/via-issues/` and adding one.
- Give each sub-issue its own number and record its parent number. Keep
  `.agents/via-issues/INDEX.md` current whenever an issue is created or moved.
  Its table records number, title, status, parent issue, and last-updated date.
- Use `.agents/via-issues/TEMPLATE.md` for every issue. Do not remove template
  sections; use `N/A` when a section does not apply.
- Keep issues small and coherent, targeting 4–5 changed files. Around 20 files
  is a soft ceiling. Split larger or unrelated work into sub-issues before
  planning; the parent tracks only its sub-issues and completes when they do.

## Non-negotiable enforcement

1. Before creating, editing, or deleting a code file, identify the issue in
   `implementing/` that covers it. If none exists, stop before changing code.
2. Touch only files listed in that issue's **Files to change**. If another file
   is needed, propose an issue update or a new issue and obtain the user's
   explicit approval before touching it.
3. If the user requests a code change without an issue, do not implement it.
   Draft the full issue using the template, show it to the user, and ask them to
   approve it, suggest edits, or reject it. Keep it in `drafting/` until
   approval.
4. Only explicit user approval counts. Silence or an unrelated reply is not
   approval.
5. If the user rejects the issue or asks to bypass the workflow, do not
   implement the change. Remind them that they set up Greenline's issue-only
   workflow and offer to revise the issue.
6. Reading, searching, read-only commands, and answering questions are allowed
   without an issue. Creating or editing files inside `.agents/via-issues/` is
   also allowed while drafting or maintaining the tracker.
7. Changes to this skill or the via-issues workflow require an issue too.

## Phase responsibilities

### Drafting

Turn the request into a complete issue, clarify material unknowns, check its
size, and propose sub-issues when needed. Do not begin implementation. Move the
issue to Planning only after explicit user approval.

### Planning

Inspect the codebase and complete **Files to change** and **Implementation
plan**. Identify risks and keep the plan within the issue's scope. Move it to
Implementing only after the user explicitly approves the plan.

### Implementing

Make only the approved changes listed in the issue. Update the progress log as
work proceeds, and run suitable tests or checks where possible. If scope or
required files change, stop and get approval for the issue update before
continuing.

### Blocked

Record what the issue is waiting on and what will unblock it. Move it back to
Planning or Implementing when the dependency, decision, or external input is
resolved, following the applicable approval gate.

### Complete

Fill in **Proof of changes**, mark acceptance criteria complete, and ask the
user to confirm completion. After confirmation, move the issue to `complete/`,
update Status and Last updated, and refresh the index.

### Skipped

For rejected, abandoned, or superseded issues, record the reason in **Notes /
Decisions**, set Status to Skipped, move the file to `skipped/`, and update the
index.
