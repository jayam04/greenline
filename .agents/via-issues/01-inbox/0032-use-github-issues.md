# 0032: Adopt native GitHub issue statuses for new work

**Status:** Inbox
**Created:** 2026-12-29   **Last updated:** 2026-12-29
**Parent issue:** N/A   **Sub-issues:** GitHub [44](https://github.com/jayam04/greenline/issues/44) and [45](https://github.com/jayam04/greenline/issues/45)
**Depends on:** N/A

## Problem / Goal
Use [GitHub issue 43](https://github.com/jayam04/greenline/issues/43) to coordinate the transition. GitHub-assigned numbers avoid collisions between branches.

## Scope
- Propose GitHub approval comments and one implementation PR per change for new work. Retain the current two-PR rules until adoption.
- Preserve existing issues and history. Exclude bulk migration.

## Acceptance criteria
- [ ] Verify explicit requirements approval before planning and file-specific plan approval before coding. Reapprove scope changes.
- [ ] Use Draft through requirements and plan review, Todo after explicit plan approval, In progress during implementation and Done after verified user confirmation. Add the `blocked` label without changing status and remove it when work resumes. Check both trackers for active and blocked work.
- [ ] Verify duplicate detection, blocked work recovery, GitHub access failures and native parent-child tracking.
- [ ] Validate issue and PR templates, non-closing references, proof and user confirmation before completion.

## Files to change
| File | Action | Reason |
|---|---|---|
| TBD | N/A | Pending approval |

## Implementation plan
Pending requirements approval.

## Progress log
- 2026-12-29 — Verified GitHub issues 43–45 in Draft, removed their phase labels and created the blocked label.
- 2026-12-29 — Created five GitHub labels and verified open Inbox issues 43–45 and both sub-issue links.

## Proof of changes
GitHub setup verified. Workflow changes pending approval.

## Notes / Decisions
This proposal replaces the unpublished draft numbered 0028. Local 0028 on master records adoption of the five-stage system.
