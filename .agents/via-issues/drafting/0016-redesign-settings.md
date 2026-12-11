# 0016: Redesign settings

**Status:** Drafting  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** 0003, 0004

## Problem / Goal
Settings contain profile, currency, theme, font, backup, and data management options. The page needs a clearer structure so users can find controls and understand consequential actions.

## Scope
- In scope: Settings information hierarchy and presentation of existing controls, status, and confirmations.
- Out of scope: New settings capabilities, backup behavior changes, and persistence/API changes.

## Acceptance criteria
- [ ] Settings are organized into clear sections and are usable on mobile and desktop.
- [ ] Theme, font, currency, pseudonym, and backup interactions retain current behavior.
- [ ] Destructive or consequential actions remain clearly identified and confirmed.
- [ ] Existing settings and theme tests pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/settings/page.tsx` | edit | Redesign the settings page hierarchy. |
| `frontend/src/components/ThemePicker.tsx` | edit | Align theme choice controls. |
| `frontend/src/components/FontProvider.tsx` | edit | Align font preference presentation if needed. |
| `frontend/src/__tests__/SettingsBackups.test.tsx` | edit | Verify backup actions remain intact. |
| `frontend/src/__tests__/SettingsFont.test.tsx` | edit | Verify font selection behavior. |

## Implementation plan
1. Filled in during Planning.

## Progress log
- 2026-12-11 — Agent drafted this sub-issue under parent 0002.

## Proof of changes
Pending implementation.

## Notes / Decisions
- Keep all existing settings choices and persistence behavior.
