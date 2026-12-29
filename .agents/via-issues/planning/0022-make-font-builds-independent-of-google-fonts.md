# 0022: Make frontend font builds independent of Google Fonts

**Status:** Planning  
**Created:** 2026-12-14   **Last updated:** 2026-12-14  
**Parent issue:** N/A   **Sub-issues:** N/A  
**Depends on:** N/A

## Problem / Goal
The production Docker build fails while processing Next.js Google font modules imported by `frontend/src/app/layout.tsx`. Next.js fetches Google font files during `next build`, so the build depends on external font network access. The reported log excerpt identifies the `Inter` module but omits the final error message, so the exact failed request still needs confirmation. Make production font loading local and predictable so the frontend image builds without downloading fonts during compilation while preserving the Inter and Figtree typography options.

## Scope
- In scope: Confirm the full Next.js font error; replace build-time Google font imports with local font assets; preserve the existing Inter and Figtree CSS variables and visual font choices; include the font license notices; verify the production frontend image build.
- Out of scope: Redesigning typography, changing font preferences or unrelated fonts, changing runtime infrastructure/network policy, and modifying other application features.

## Acceptance criteria
- [ ] The exact build failure is confirmed from the complete Next.js/Docker output.
- [ ] Production build no longer imports Inter or Figtree through `next/font/google` or fetches those assets during `next build`.
- [ ] Inter and Figtree remain selectable/rendered through their existing CSS variables and local font files.
- [ ] Font license notices are included with the local assets.
- [ ] The frontend production Docker build succeeds, and TypeScript/lint checks pass.

## Files to change
| File | Action (add / edit / delete) | Reason |
|---|---|---|
| `frontend/src/app/layout.tsx` | edit | Configure Inter and Figtree through local font files instead of build-time Google font fetching. |
| `frontend/src/app/fonts/InterVariable.woff2` | add | Provide the local Inter font asset used by the build. |
| `frontend/src/app/fonts/FigtreeVariable.woff2` | add | Provide the local Figtree font asset used by the build. |
| `frontend/src/app/fonts/OFL.txt` | add | Retain the applicable font license notices with vendored assets. |

## Implementation plan
1. Confirm the full Next.js build error and identify whether the Google font fetch is the failing operation. The provided excerpt is incomplete; the Docker build could not be rerun in this environment because Docker socket access is denied.
2. Obtain the Latin variable font assets from the official Inter and Figtree projects, verify their weight/style axes and SIL Open Font License notices, and add the assets and license text to the listed paths.
3. Replace the `Inter` and `Figtree` imports from `next/font/google` in `layout.tsx` with `next/font/local` definitions that preserve `--font-inter`, `--font-heading`, normal style, variable weight ranges, and `display: swap`. Remove Inter from the Google Fonts stylesheet URL to avoid loading a second Inter copy; retain unrelated font choices and links.
4. Run the frontend production build, TypeScript, lint, and frontend tests. Verify the resulting build does not request Google-hosted Inter or Figtree files and that the font settings still select Inter and Figtree headings.
5. Run the production Docker image build where Docker access is available and record its result. If this environment still denies Docker access, document that limitation and provide the exact command for user-side verification.

## Progress log
- 2026-12-14 — User asked to plan and implement Issue 0022, approving the draft for Planning. Agent inspected the layout and local font inventory; confirmed Inter and Figtree use `next/font/google` and no local copies exist.
- 2026-12-14 — Attempted the production Docker build to capture the complete error. The first attempt could not create Docker Buildx state in the read-only Docker config; retry with a temporary config was blocked by denied Docker socket access. No application files were changed.

## Proof of changes
Planning only; no application implementation changes made. Docker reproduction unavailable in this environment (`permission denied` connecting to `/var/run/docker.sock`).

## Notes / Decisions
- The supplied log excerpt omits the final error text, so the precise failed font request is not yet confirmed. Planning should verify it before implementation.
- Issue 0021 does not authorize edits to `frontend/src/app/layout.tsx`; font build work is tracked separately.
- Prefer local font assets with their licenses over depending on external Google Fonts access during Docker compilation.
- Official font information: Inter is an OFL variable family in [Google Fonts](https://github.com/google/fonts/tree/main/ofl/inter); Figtree's OFL text is in [Google Fonts](https://github.com/google/fonts/blob/main/ofl/figtree/OFL.txt). Verify the selected asset files and license notices at implementation time.
