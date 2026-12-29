# 0002: Redesign Greenline frontend

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** N/A   **Sub-issues:** 0003–0018  
**Depends on:** N/A

## Problem / Goal
Greenline's frontend has grown across 14 routes, a shared navigation shell, reusable UI components, and multiple chart and form patterns. A coordinated redesign is needed so the full experience feels consistent while users can continue to rely on existing routes, data, and interactions.

## Scope
- In scope: Coordinate the shared foundation, app shell, overview, investing, cashflow, account, settings, login, and print-view redesign sub-issues.
- Out of scope: Backend/API behavior, financial calculations, route removal, and redesign work performed directly under this parent instead of its sub-issues.

## Acceptance criteria
- [ ] Sub-issues 0003–0018 cover every current frontend route and shared shell.
- [ ] Every sub-issue has its own scope, acceptance criteria, files-to-change list, and phase status.
- [ ] The index lists the parent and every sub-issue with correct parent and status fields.
- [ ] The parent is completed only after all sub-issues are complete and verified.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `.agents/via-issues/INDEX.md` | edit | Track the redesign parent and all sub-issues. |
| `.agents/via-issues/drafting/0003-establish-shared-design-foundations.md` | add | Draft the design foundation sub-issue. |
| `.agents/via-issues/drafting/0004-redesign-app-shell-hairline-icons.md` | add | Draft the app shell and Hairline icon sub-issue. |
| `.agents/via-issues/drafting/0005-redesign-overview-dashboard.md` | add | Draft the overview sub-issue. |
| `.agents/via-issues/drafting/0006-redesign-investment-portfolio.md` | add | Draft the portfolio sub-issue. |
| `.agents/via-issues/drafting/0007-redesign-investment-holdings.md` | add | Draft the holdings sub-issue. |
| `.agents/via-issues/drafting/0008-redesign-investment-transactions.md` | add | Draft the investment transactions sub-issue. |
| `.agents/via-issues/drafting/0009-redesign-investment-valuations.md` | add | Draft the valuations sub-issue. |
| `.agents/via-issues/drafting/0010-redesign-investment-reconciliation.md` | add | Draft the discrepancies sub-issue. |
| `.agents/via-issues/drafting/0011-redesign-cashflow-overview.md` | add | Draft the cashflow overview sub-issue. |
| `.agents/via-issues/drafting/0012-redesign-cashflow-transactions.md` | add | Draft the cashflow transactions sub-issue. |
| `.agents/via-issues/drafting/0013-redesign-bank-transactions.md` | add | Draft the bank transactions sub-issue. |
| `.agents/via-issues/drafting/0014-redesign-categories.md` | add | Draft the category management sub-issue. |
| `.agents/via-issues/drafting/0015-redesign-account-management.md` | add | Draft the account management sub-issue. |
| `.agents/via-issues/drafting/0016-redesign-settings.md` | add | Draft the settings sub-issue. |
| `.agents/via-issues/drafting/0017-redesign-login.md` | add | Draft the login sub-issue. |
| `.agents/via-issues/drafting/0018-redesign-print-transactions.md` | add | Draft the print view sub-issue. |
| `.agents/changelog.md` | edit | Record tracker changes per repository policy. |

## Implementation plan
1. Filled in during Planning after approval of this issue and its parent plan.

## Progress log
- 2026-12-11 — User approved the redesign issue-set plan; agent drafted the parent and sub-issues.

## Proof of changes
Pending implementation and verification of sub-issues.

## Notes / Decisions
- Preserve existing routes, data behavior, and core information architecture across the redesign.
- All work remains in Drafting until the user explicitly approves this issue set. No frontend code is authorized by this parent while it is in Drafting.
