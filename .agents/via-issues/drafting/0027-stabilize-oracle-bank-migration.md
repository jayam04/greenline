# 0027: Make Oracle bank transaction migration v016 safe to retry

**Status:** Drafting
**Created:** 2026-12-29   **Last updated:** 2026-12-29
**Parent issue:** N/A   **Sub-issues:** N/A
**Depends on:** N/A

## Problem / Goal
Onboarding encountered ORA-01451 when v016 requested NULL on an already nullable cashflow_payments.cashflow_id. The migration attempts to drop the foreign key before this statement. Oracle commits DDL independently, so interruption can leave a partially changed schema. Startup can still report healthy while the migration remains unrecorded.

## Scope
- Cover fresh, legacy and interrupted Oracle v016 states and repeat startup.
- Exclude unrelated migrations, UI changes and changes to global startup policy.

## Acceptance criteria
- [ ] Reproduce the failure on a disposable Oracle schema and add a regression test.
- [ ] Handle an already nullable column, a required legacy column and a missing foreign key. Verify exactly one correct ON DELETE SET NULL relationship.
- [ ] Preserve linked and standalone payments and verify existing metadata survives reruns.
- [ ] Verify two migration runs finish with one v016 record and no repeated schema changes. Unexpected failures remain visible and do not mark v016 applied.

## Files to change
| File | Action | Reason |
|---|---|---|
| TBD | N/A | Identify during Planning |

## Implementation plan
Pending issue approval. Start with a failing Oracle regression test after plan approval.

## Progress log
- 2026-12-29 — Agent checked master at 65a814b and traced the v016 SQL and version recording order.

## Proof of changes
Pending implementation and verification.

## Notes / Decisions
Use an isolated test schema. Coordinate with issue 0021 on bank transaction coverage.
