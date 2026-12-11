# 0003: Establish shared design tokens and UI foundations

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** N/A

## Problem / Goal
Shared colors, spacing, typography, borders, and base controls currently come from multiple visual conventions. A common foundation will make route redesigns cohesive and preserve the app's existing theme support.

## Scope
- In scope: Define shared design tokens and update the foundational button/card styling used across the frontend.
- Out of scope: Route-specific layouts, new business behavior, and removing existing light, dark, system, or user-selected theme behavior.

## Acceptance criteria
- [ ] Shared tokens define consistent color, typography, spacing, border, and focus treatments.
- [ ] Base button and card components use the shared visual foundation.
- [ ] Light, dark, and system theme behavior remains supported.
- [ ] Existing theme tests pass and foundation-specific visual states are covered.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/globals.css` | edit | Establish global tokens and baseline styling. |
| `frontend/src/styles/common.ts` | edit | Align shared style definitions with the token system. |
| `frontend/src/components/ui/button.tsx` | edit | Apply the shared button treatments. |
| `frontend/src/components/ui/card.tsx` | edit | Apply consistent card surfaces and borders. |
| `frontend/src/__tests__/OliveTheme.test.tsx` | edit | Verify theme compatibility with the new foundation. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Preserve current theme preference controls and stored user choices.
