---
name: test-driven-development
description: >-
  Provides end-to-end Test-Driven Development (TDD) procedures, test scaffolding patterns,
  and verification runbooks for backend (pytest/Oracle) and frontend (vitest/playwright).
  Activate when writing new features, debugging calculations, fixing bugs, or implementing tests.
---

# Test-Driven Development (TDD) Skill

This skill guides feature and fix work with test-first authoring and GitHub Actions-only execution.

## Instruction Precedence

This skill is subordinate to and explicitly defers to higher-priority system and developer instructions.

---

## 5-Step TDD Workflow

```mermaid
graph LR
    A["1. Requirement / Specification"] --> B["2. Write Tests First"]
    B --> C["3. Implement (Green)"]
    C --> D["4. Refactor & Verify"]
    D --> E["5. Provide Proposed Commit Message"]
```

### Step 1: Requirement / Specification
- Identify input contracts, output contracts, and mathematical formulas.
- Enumerate edge cases: zero values, negative balances, missing exchange rates, split payments, and database constraints.

### Step 2: Write Tests First
- Create or update backend test files in `services/networth/tests/` or frontend test suites **before** writing application code.
- Refer to [Backend Testing Guide](./references/backend_testing_guide.md) for async DB fixture patterns.
- Do not execute tests locally. The first test execution happens in GitHub Actions after pushing the branch and opening or updating its pull request.

### Step 3: Implement
- Write the minimal, cleanest application logic necessary to satisfy the test assertions.
- Commit and push the changes so GitHub Actions can execute the tests.

### Step 4: Refactor & Verify in GitHub Actions
- Inspect the Actions run for the **latest pull request commit** and review every required job and test suite.
- Treat failed, cancelled, stale, skipped, missing, and incomplete required checks as unverified. Fix failures, push a correction, and inspect the resulting run.
- Do not run automated tests, type checks, or linters locally, at environment startup, or through pre-push hooks.
- Record the latest commit SHA, Actions run link, required check results, and remaining failures or risks on the issue and PR.

### Step 5: Provide Proposed Commit Message
- Whenever repository or workspace files have been created, modified, deleted, renamed, or moved, append the proposed commit message as a dedicated block at the very end of your final response:
  ```text
  Commit Message:
  <type>(<scope>): <imperative summary>
  ```
- Strictly omit for read-only inspection, searches, tests or commands that do not modify repository files, planning turns before user approval, and purely conversational responses.
- Refer to [Conventional Commit Skill](../conventional-commit/SKILL.md) for authoritative commit types and scopes.

---

## Reference Guides

- [Backend Testing Guide](./references/backend_testing_guide.md): Oracle async test fixtures, API client overrides, and engine testing patterns.
- [Frontend Testing Guide](./references/frontend_testing_guide.md): Component, TypeScript, and Playwright patterns. Execute these checks through PR CI only.
