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
| .agents/via-issues/01-inbox/0032-use-github-issues.md (move through 02-planned and 05-implemented) | edit | GitHub issue 43 |
| .agents/via-issues/INDEX.md | edit | GitHub issue 43 |
| .agents/changelog.md | edit | GitHub issue 43 |
| .agents/skills/via-issues-only/SKILL.md | edit | GitHub issue 44 |
| .github/ISSUE_TEMPLATE/agentic-issue.yml | add | GitHub issue 45 |
| .github/PULL_REQUEST_TEMPLATE.md | add | GitHub issue 45 |

## Implementation plan
1. Document GitHub discovery and duplicate checks, explicit requirements and file-specific plan approvals, status updates and recovery. Preserve legacy rules. Check examples for missing or superseded approval, access failure, blocking, resumption and parent closure.
2. Create a GitHub issue form and a PR template. Document post-creation Draft assignment in the skill because the form cannot guarantee status. Validate YAML, required fields, unique IDs, evidence, approval links and non-closing references.
3. Use local 0032 for the transition planning PR and a separate implementation PR covering both children. Verify native statuses, blocked label, parent links and child evidence. Require confirmation before closing children, then the parent. Keep the existing local tracker for legacy work.

Risks include stale approvals, unavailable GitHub access and automatic issue closure. Recheck scope and permissions before edits and use non-closing links.

## Progress log
- 2026-12-29 — User requested completion of the agreed status workflow. Prepared the plan for explicit review.
- 2026-12-29 — Verified GitHub issues 43–45 in Draft, removed their phase labels and created the blocked label.
- 2026-12-29 — Created five GitHub labels and verified open Inbox issues 43–45 and both sub-issue links.

## Proof of changes
GitHub setup verified. Workflow changes pending approval.

## Notes / Decisions
This proposal replaces the unpublished draft numbered 0028. Local 0028 on master records adoption of the five-stage system.
