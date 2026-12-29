# 0014: Redesign categories

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
The categories route manages the labels used to understand cashflow. It should make category hierarchy and management actions clearer while preserving existing category data and editing behavior.

## Scope
- In scope: Category list layout, responsive presentation, and category modal styling.
- Out of scope: Category assignment rules, reporting calculations, and API changes.

## Acceptance criteria
- [ ] Category names and management actions are clear and accessible.
- [ ] Existing create/edit/delete workflows continue to work.
- [ ] Empty and loading states are consistent with the redesigned system.
- [ ] Category route behavior is covered by an appropriate component test.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/(cashflow)/categories/page.tsx` | edit | Redesign the categories route. |
| `frontend/src/components/CategoryModal.tsx` | edit | Align category editing forms. |
| `frontend/src/__tests__/CategoryPage.test.tsx` | add | Cover category route and management behavior. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve category identifiers, labels, and mutation behavior.
