# 0027: Make Oracle bank transaction migration v016 safe to retry

**Status:** Planning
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
| services/networth/tests/test_migrations.py | edit | Reproduce v016 failure and verify recovery on Oracle |
| services/networth/app/db/migrations.py | edit | Make v016 conditional and preserve payment metadata |
| .agents/via-issues/INDEX.md | edit | Track phase |
| .agents/via-issues/planning/0027-stabilize-oracle-bank-migration.md | move and edit | Record approvals, progress and proof across phases |
| .agents/changelog.md | edit | Record changes and verification |

## Implementation plan
1. Use a disposable Oracle Free schema. Run the existing migration test and add failing cases for fresh, legacy, missing-key and already-correct schemas. Seed linked and standalone payments including partially populated metadata. Isolate DDL tests because Oracle commits schema changes implicitly.
2. Backfill each missing field independently. Inspect Oracle column nullability before issuing MODIFY. Preserve a correct enabled foreign key. Repair missing or incompatible cashflow links only and propagate unexpected errors. Leave other dialects and startup policy unchanged.
3. Exercise interruption before version recording and verify retry repairs the schema. Assert data preservation, exactly one enabled SET NULL relationship, one version record after success and none after failure. Verify the second run issues no v016 DDL.
4. Run pytest for test_migrations.py, test_migration_layout.py and test_bank_transactions.py, then the backend suite against disposable data. Record results and inspect the final schema.

## Progress log
- 2026-12-29 — Agent checked master at 65a814b and traced the v016 SQL and version recording order.

- 2026-12-29 — User requested work begin. Agent verified master a0f9a32 and found a nullable column, enabled SET NULL key and zero v016 records in local Oracle. Plan awaiting approval.

## Proof of changes
Pending implementation and verification.

## Notes / Decisions
Use an isolated test schema. Coordinate with issue 0021 on bank transaction coverage.
