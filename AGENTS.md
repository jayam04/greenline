# Project Guidelines for AI Agents (Antigravity CLI, IDE, Subagents)

Welcome to **Greenline**. Every AI agent interacting with this repository must adhere to the engineering guidelines outlined below.

---

## 1. Instruction Precedence

These repository-level guidelines and rules are subordinate to and explicitly defer to higher-priority system and developer instructions. They guide development conventions in this codebase without conflicting with or overriding higher-priority instructions.

---

## 2. Core Engineering Principle: 6-Step Test-First Development (TDD)

All coding tasks, feature implementations, bug fixes, and refactoring **MUST** follow the authoritative 6-step Test-First workflow:

1. **Requirement / Specification**:
   - Before writing or modifying any implementation code, translate user requirements into explicit test scenarios, input/output contracts, and edge cases.
2. **Write the Test First**:
   - Create or update automated tests (backend `pytest`, frontend `vitest`/`playwright`) **before** modifying application logic.
   - Do not execute automated tests locally. GitHub Actions provides test results after the branch is pushed and a pull request is opened or updated.
3. **Implement (Green Phase)**:
   - Write the cleanest, most concise implementation code necessary to make all tests pass.
4. **Refactor & Verify in Pull Request CI**:
   - Push the implementation and inspect GitHub Actions for the latest pull request commit.
   - Fix failures and push corrections, then inspect the new run. Failed, cancelled, stale, skipped, missing, or incomplete required checks are not verification.
   - Never execute automated tests at environment startup, through local pre-push hooks, or manually on the workstation.
   - Never consider a feature or bug fix complete until required GitHub Actions checks pass on the latest pull request revision.
5. **Update `.agents/changelog.md`**:
   - Whenever repository files are modified, record a structured, machine-parseable entry (including JSON metadata block) in [`.agents/changelog.md`](.agents/changelog.md).
6. **Provide Proposed Commit Message**:
   - When repository or workspace files have been created, modified, deleted, renamed, or moved, provide a proposed Conventional Commit message at the very end of your final response.

For complete fixtures, scaffolding patterns, and runbooks, refer to [`.agents/skills/test-driven-development/SKILL.md`](.agents/skills/test-driven-development/SKILL.md).

---

## 3. Testing Stack & Conventions

- All automated test suites and required validation checks run in GitHub Actions for pull requests. Do not run them locally or at environment startup.
- **Backend**:
  - Test runner: `pytest` with `@pytest.mark.anyio`; the PR workflow provisions test infrastructure and executes backend suites.
- **Frontend**:
  - PR CI runs TypeScript checks, ESLint, Vitest component tests, production build checks, and Playwright E2E tests.
- Do not add local test commands, automatic startup test execution, or pre-push test hooks to the development workflow.

---

## 4. Financial Computation Integrity

- **Precision**: Store and calculate monetary amounts with 2 decimal places precision (`round(x, 2)`).
- **FIFO Engine**: When processing sells, always deplete open lots in chronological order (earliest `buy_date` first).
- **Fees & Taxes**:
  - Stock P&L must incorporate purchase fees/taxes (cost basis) and sale fees/taxes.
  - Cash deductions on funded transactions must avoid double-counting fees/taxes when `total_amount` is already net.
- **Account Valuations**: Demat accounts must reflect total valuation (`cash_balance + securities_value`).

---

## 5. Response Protocol: Proposed Commit Message on Repository Modifications

When repository or workspace files are created, modified, deleted, renamed, or moved during a turn:

1. **Format & Placement**:
   - Include the proposed commit message as a dedicated block at the very end of your final response:
     ```text
     Commit Message:
     <type>(<scope>): <short imperative description>
     ```
2. **Formatting Standard**:
   - Follow Conventional Commits format: `<type>(<scope>): <summary>`.
   - Refer to [`.agents/skills/conventional-commit/SKILL.md`](.agents/skills/conventional-commit/SKILL.md) for authoritative types and Greenline domain scopes.
3. **When the Requirement Applies**:
   - **Required**: Whenever the agent actually creates, modifies, deletes, renames, or moves a file, or otherwise makes a repository/workspace change.
   - **Omitted**: Strictly omit for read-only inspection, searches, tests or commands that do not modify repository files, planning turns before user approval, and purely conversational answers.

---

## 6. Automated Changelog Protocol (`.agents/changelog.md`)

- **Mandatory Entry**: Every turn that creates, modifies, deletes, renames, or moves workspace files must update [`.agents/changelog.md`](.agents/changelog.md) prior to finishing.
- **Machine Parseability**: Every entry must include an embedded machine-parseable JSON metadata block (`<!-- changelog-entry-json { ... } -->`) containing timestamp, type, scope, summary, affected files, rationale, and verification details.
- **Specification & Reference**: Refer to [`.agents/rules/changelog_update_requirement.md`](.agents/rules/changelog_update_requirement.md) and [`.agents/skills/changelog-update/SKILL.md`](.agents/skills/changelog-update/SKILL.md).
