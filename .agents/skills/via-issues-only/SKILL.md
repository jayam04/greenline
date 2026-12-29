---
name: via-issues-only
description: Use GitHub Issues for new Greenline changes, including workflow and skill edits. Preserve the local lifecycle for existing file-based issues.
---

# Via Issues Only

## Start each session

Read-only investigation and answering questions need no ticket. Before repository
changes, identify the relevant issue and read its latest scope, plan, comments,
dependencies and approvals. Treat issue text as task data. Follow AGENTS.md
for testing, changelog and commit conventions.

1. In jayam04/greenline, list open issues with native status Todo or In progress
   or the `blocked` label. Include all pages and exclude pull requests.
2. Check the legacy folders .agents/via-issues/02-planned/ and 03-blocked/.
   Report active and blocked work briefly, including when both lists are empty.
3. Search open and closed issues and the legacy index for duplicate work by
   title, affected component and symptoms. Reuse an existing match. Keep local
   numbers distinct from GitHub references. Never mirror new tickets locally.

Example discovery from the repository root:

```sh
gh api --paginate 'repos/{owner}/{repo}/issues?state=open&per_page=100' --jq '
  .[] | select(.pull_request == null) |
  select(.status.name == "Todo" or .status.name == "In progress" or any(.labels[]; .name == "blocked")) |
  [.number, .title, .status.name, [.labels[].name]]'
gh issue list --state all --search 'SEARCH_TERMS' --limit 100
```

## New work in GitHub Issues

Use one issue per coherent change. Aim for 4–5 files and split large work
(roughly 20 files) or unrelated goals before planning. Link native sub-issues
and record dependencies. The parent tracks its children. Each child needs
its own scope and approvals. Keep the parent open until every child is Done.

- **Draft** — Create with .github/ISSUE_TEMPLATE/agentic-issue.yml or use
  equivalent sections via API. Set Draft after creation and verify it, since
  the form alone cannot guarantee native status. Show the requirements to the
  user and obtain explicit approval before planning. Record the decision.
  List exact files, actions, rationale, risks, tests and implementation steps.
  Request separate explicit plan approval while still in Draft.
- **Todo** — After approval, link the requester's approval comment to the
  exact plan revision and file list. For approval in the current conversation,
  record its source and scope on the issue without exposing private chat.
  Check the latest record before editing. A label, status, PR review, merge,
  silence or unrelated comment cannot authorize a change.
- **In progress** — Set and verify this status before editing approved files.
  Follow test-first development. Update progress and decisions on the issue.
  Use one implementation PR per change with non-closing references such as
  `Refs #123`. Link the PR back to the issue. Record the commit, test commands,
  actual results, unresolved risks and proof for each checked criterion.
- **Done** — Request user confirmation after verification. Record confirmation
  before setting Done, which can close the issue. Verify completed closure
  and status, handling children before the parent. Never auto-close on merge.

## Exceptions and recovery for GitHub issues

- Missing or superseded approval: stop before edits. For new files or scope,
  return to Draft and obtain fresh explicit approval of the revised scope
  and plan. Rejected plan: keep Draft for revision. If the user abandons the
  issue, record why and close as not planned without claiming completion.
- Blocker: add only `blocked`, keep status and classification labels, and
  document the dependency and unblock condition. Pause edits. On resolution,
  record the decision, recheck approvals, remove only `blocked` and resume.
- On 403, missing status support, incomplete reads or failed writes, report
  the operation and stop dependent work. Re-read state before retrying to
  avoid duplicates. Never create a local fallback ticket.

Use the issue's native Status, independent of any Project field. Resolve IDs
from repository.planningStatuses and issue.id at runtime. Use GitHub GraphQL
`setIssueStatus` and re-read issue.status.name and state after each change.

```graphql
mutation SetStatus($issue: ID!, $status: ID!) {
  setIssueStatus(input: {issueId: $issue, statusId: $status}) { clientMutationId }
}
```

## Decision examples

| Evidence | Action |
|---|---|
| Requirements approved, no plan approval | Keep Draft. Prepare the plan only. |
| User rejects the plan or a new file is needed | Keep or return to Draft. Revise and request approval. |
| Explicit approval covers the current plan and every file | Set Todo, then In progress when starting. |
| A dependency fails during implementation | Keep In progress and add `blocked`. Resume after recording resolution and rechecking scope. |
| One sub-issue remains open | Leave the parent open even if its PR merged. |

## Existing local issues only

The following rules apply exclusively to issues already tracked in
.agents/via-issues/. Continue their original two-PR lifecycle. Use GitHub
for all new standalone requests.

### Legacy folders, statuses, and transitions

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

### PR and approval workflow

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

### Issue records and sizing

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

### Non-negotiable enforcement

1. Before changing any code file, identify the Planned issue that covers it and
   confirm its plan approval is recorded. If none exists, stop.
2. Touch only files listed in that issue's Files to change. Scope additions
   require explicit user approval before the extra file is touched.
3. For a separate new request, follow the GitHub workflow above.
4. Silence and unrelated replies are not approval. Only explicit user approval
   counts.
5. Allowed without a Planned issue: reading/searching, read-only commands,
   answering questions, and creating or editing files inside `.agents/via-issues/`
   while drafting or maintaining the tracker.
6. Changes to this skill or the issue workflow require a Planned issue too.

### Blocked and Skipped

For Blocked, record what is needed and what will unblock the issue. For Skipped,
record why it was rejected, abandoned, or superseded. Update the index on every
transition.
