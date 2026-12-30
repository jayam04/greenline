---
name: test-first-development
description: Enforces test-driven development (TDD) and test-first verification across all coding, fixing, and refactoring tasks.
trigger: always_on
---

# Test-First Development (TDD) Rule

## Instruction Precedence

This repository rule is subordinate to and explicitly defers to higher-priority system and developer instructions.

## Mandatory 6-Step Workflow

When performing ANY task that involves creating, modifying, fixing, or refactoring code, follow this authoritative 6-step workflow:

1. **Requirement / Specification**:
   - Translate requirements into explicit test scenarios, input/output contracts, and edge cases.

2. **Write the Test First**:
   - Add or update automated unit, integration, or E2E tests **before** touching application logic.
   - Do not execute tests locally. GitHub Actions runs them after the branch is pushed and a pull request is opened or updated.

3. **Implement (Green Phase)**:
   - Write the cleanest, most concise implementation code required to make all tests pass.

4. **Refactor & Verify in Pull Request CI**:
   - Push the changes and inspect GitHub Actions for the latest pull request commit.
   - Treat failed, cancelled, stale, skipped, missing, and incomplete required checks as unverified. Fix failures, push corrections, and inspect the new run.
   - Do not run tests or other automated validation locally, at environment startup, or through pre-push hooks.
   - A task is not verified until required GitHub Actions checks pass on the latest pull request revision.

5. **Update `.agents/changelog.md`**:
   - Whenever repository files are modified, record a structured entry with an embedded JSON metadata block (`<!-- changelog-entry-json { ... } -->`) in [`.agents/changelog.md`](file:///home/jayampatel/swe/greenline/.agents/changelog.md).

6. **Provide Proposed Commit Message**:
   - When repository or workspace files have been created, modified, deleted, renamed, or moved, append the proposed commit message at the very end of your final response per the commit message protocol.

For full test fixtures, scaffolding patterns, and runbooks, refer to [`.agents/skills/test-driven-development/SKILL.md`](../skills/test-driven-development/SKILL.md).
