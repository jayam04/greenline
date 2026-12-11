# 0003: Refine shared design tokens and core controls

**Status:** Implementing  
**Created:** 2026-12-11   **Last updated:** 2026-12-11  
**Parent issue:** 0002   **Sub-issues:** N/A  
**Depends on:** N/A

## Problem / Goal
Greenline already has five theme palettes, dark variants, semantic financial colors, chart colors, typography, and radius tokens. However, the shared control styling does not consistently use that system, and the `--card` and `--popover` aliases are fixed to a near-white color in every palette, including dark mode. Refine the existing system so surfaces and core controls remain legible and coherent across themes without introducing a second design system or changing app behavior.

## Scope
- In scope: Correct semantic card/popover aliases in all five palettes and their light/dark modes; refine shared Button and Card styling to use existing tokens; rename and expand the design-token regression test.
- Out of scope: Route-specific layouts, sidebar/common StyleX styles, inputs and badges, new theme choices, theme/font/texture preference behavior, new runtime dependencies, and financial/business logic.

## Acceptance criteria
- [ ] In each of the five palettes and both light and dark modes, `--card` and `--popover` resolve to the active `--surface` rather than a fixed near-white value.
- [ ] The existing semantic token names and backward-compatible aliases remain available.
- [ ] Button and Card use the shared radius, surface, border, shadow, and focus tokens; button labels and card titles use sentence case and normal tracking.
- [ ] Existing Button exports, variant and size options, Base UI behavior, disabled/error states, and Card exports remain compatible.
- [ ] Theme behavior, font choices, optional texture, and financial gain/loss meanings remain unchanged.
- [x] Normal text meets WCAG AA contrast (4.5:1); large text and essential component/focus boundaries meet 3:1 across all ten theme/mode combinations.
- [ ] Automated tests cover the token matrix and core control class contracts; the frontend type check, lint, and full Vitest suite pass. Focused token tests pass (25/25), and typecheck passes; full Vitest has one unrelated existing ClientLayout expectation failure (276/277), and lint has 11 existing warnings.
- [ ] Visual review confirms cards, popovers, buttons, focus, disabled, and gain/loss states are legible in all five palettes in both modes. Automated color contrast checks pass; manual browser review remains pending.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/globals.css` | edit | Map card and popover aliases to the active surface while preserving existing theme tokens. |
| `frontend/src/components/ui/button.tsx` | edit | Apply token-based shape, typography, and interaction styling without changing the public API. |
| `frontend/src/components/ui/card.tsx` | edit | Apply token-based card surface, border, radius, shadow, and title styling. |
| `frontend/src/__tests__/OliveTheme.test.tsx` | delete | Rename the narrowly named theme test to reflect its expanded token coverage. |
| `frontend/src/__tests__/DesignTokens.test.tsx` | add | Cover theme aliases and shared Button/Card contracts. |

## Implementation plan
1. Use Hairline MCP `search_components` and `get_component` for its Button and read the theming guidance before implementation. Keep the existing Base UI primitive and `Button`/`buttonVariants` API; use Hairline's component as a design reference, not as a replacement install.
2. Rename `OliveTheme.test.tsx` to `DesignTokens.test.tsx`, preserve its base-color checks, and add failing assertions for `--card`/`--popover` across all five palettes in light and dark modes and for semantic Button/Card classes.
3. Update `globals.css` so card and popover aliases follow `var(--surface)` in every palette and mode. Retain all palette definitions, semantic aliases, typography/radius/shadow tokens, fonts, and texture preferences.
4. Refine `button.tsx` and `card.tsx`: remove square-corner/uppercase tracking treatment; use the existing control/card radii and semantic surface, border, shadow, and focus tokens; preserve the current size map, variants, exports, and Base UI behavior.
5. Run the focused Vitest test, `npx tsc --noEmit`, `npm run lint`, and the full Vitest suite from `frontend/`. Manually review the ten palette/mode combinations and record contrast and visual results in Proof of changes.

## Progress log
- 2026-12-11 — User requested full planning of issue 0003 and approved the proposed plan for implementation.
- 2026-12-11 — Agent inspected the theme tokens and controls, consulted Hairline Button/theming/MCP documentation, and recorded the implementation plan.
- 2026-12-11 — Hairline MCP became available; agent searched and inspected the Button props, states, and design guidance.
- 2026-12-11 — Added full light/dark palette contrast checks and token alias assertions; focused DesignTokens suite passes (25/25). Updated semantic colors, Button and Card styling.
- 2026-12-11 — TypeScript check passed. ESLint completed with 0 errors and 11 warnings in unrelated files. Full Vitest: 276/277 passed; the existing ClientLayout test expects `min-h-screen`, but implementation has `min-h-dvh`. Not changed because it is outside this issue’s approved file list.

## Proof of changes
Focused verification: `npx vitest run src/__tests__/DesignTokens.test.tsx` — 25 passed. `npx tsc --noEmit` — passed. `npm run lint` — 0 errors, 11 warnings in unrelated files. Full `npx vitest run` — 276 passed, 1 failed: `src/__tests__/ClientLayout.test.tsx` expects `min-h-screen` while the rendered wrapper uses `min-h-dvh`. Automated contrast matrix checks all ten theme/mode combinations and passes text (4.5:1) and focus (3:1) thresholds. Manual browser review is pending.

## Notes / Decisions
- Hairline references: [Button](https://hairlineui.com/ui/button), [Theming](https://hairlineui.com/ui/theming), and [MCP setup/tools](https://hairlineui.com/ui/mcp). Hairline documents a public no-key MCP endpoint, React 19/Tailwind v4 compatibility, and standard shadcn CSS variables. This project uses React 19, Tailwind v4, and shadcn-compatible variables.
- Hairline MCP `search_components` and `get_component` were used to inspect Button. Its crisp token-based borders, reduced-motion press state, focus-retaining loading state, and accessible disabled state informed the local styling. Keep the existing Base UI/CVA API; do not install Hairline Button.
- `styles/common.ts` is excluded because it contains sidebar styles owned by the app-shell issue. Existing alias names remain; only the hard-coded card/popover values are corrected.
