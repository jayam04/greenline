# 0015: Redesign account management

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
Account management covers bank and demat accounts as well as assets. The redesign should make account types, balances, and management actions easier to compare without changing valuation or account behavior.

## Scope
- In scope: Accounts route, account and asset presentation, and modal styling.
- Out of scope: Account valuation calculations, asset mutations beyond existing flows, and backend changes.

## Acceptance criteria
- [ ] Bank and demat accounts are easy to distinguish and compare responsively.
- [ ] Account ordering, filters, balances, and create/edit actions remain functional.
- [ ] Existing account and asset modal interactions are preserved.
- [ ] Account page and modal regression tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/accounts/page.tsx` | edit | Redesign account overview and management. |
| `frontend/src/components/AccountModals.tsx` | edit | Align account and asset forms. |
| `frontend/src/components/AccountCustomizationModal.tsx` | edit | Align account customization. |
| `frontend/src/__tests__/AccountsPageRedesign.test.tsx` | edit | Verify account route behavior. |
| `frontend/src/__tests__/AccountModals.test.tsx` | edit | Preserve modal behavior. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve account valuation semantics, including cash and securities totals.
