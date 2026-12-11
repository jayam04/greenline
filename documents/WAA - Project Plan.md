# Web Application Architecture Project Plan

**Course:** TU059 MSc Computer Science - Advanced Software Development  
**Institution:** TU Dublin, City Campus  
**Author:** Jayam Patel (A00083216)  
**Document status:** Expanded project plan  
**Prepared:** 11 December 2026  
**Source report:** *WAA - Project Plan.pdf* (12 October 2026)

> The source report uses “To Be Peppermint” on its cover. The current repository and product documentation use **Greenline**, which is used as the project name here. This document expands the source report and distinguishes its original architecture proposal from the implementation currently present in the repository.

## Project Functionality

Greenline is a self-hosted personal finance and investment application. It brings bank balances, brokerage and demat accounts, investment transactions, cash movements, and net-worth history into one place. Users can review their finances in a chosen currency, understand how their assets are allocated, and inspect how income and spending move through categories.

The central engineering challenge is financial correctness. A wrong balance or cost basis can mislead a user’s decisions. Greenline therefore needs consistent transaction records, chronological FIFO lot accounting, fee and tax treatment, currency conversion, and clear handling of recalculated historical values. The user interface must make those figures understandable without hiding their source or status.

The original report proposed replacing a tightly coupled Next.js and SQLite application with a client-server design using Next.js, FastAPI, and Oracle. The current repository has developed further: it contains a Next.js frontend and separate FastAPI services for core finance, net-worth history, and community features, with Oracle storage, Redis caching, RabbitMQ recalculation messages, Auth0 integration, and scheduled market and snapshot work. The chosen direction is a modular service-based application. Domain services can be separated where there is a clear operational reason, while related financial records remain under shared integrity controls.

This plan describes the user needs, functional and quality requirements, current architecture, API and data flows, security approach, delivery phases, verification strategy, risks, and open operational decisions.

### The problem for users

Personal financial information is often split across bank applications, brokerage portals, spreadsheets, and market-data sites. This makes it difficult to answer basic questions consistently:

- What is my current net worth across all accounts?
- How much of it is cash, securities, or another asset class?
- What is the cost basis and unrealized or realized gain for an investment?
- How much did I earn, spend, save, or invest during a period?
- Which transactions or accounts explain a change in a displayed balance?

Manual consolidation is repetitive and can introduce errors. Different applications may use different currencies, dates, fees, or definitions of return. Greenline aims to provide one user-specific view while preserving transaction-level detail for review.

### Original technical baseline

The October 2026 report describes the initial application as a one-layered Next.js application using SQLite for storage. That was a useful starting point because one codebase is easy to run and lets a small team build a working prototype quickly. As functionality grows, however, placing presentation, API handling, persistence, and financial calculations together increases coupling. Changes become harder to isolate, test, deploy, and scale.

The source report also notes that a large financial dataset can require more query and processing capacity, and that coupling the application to one framework limits technology choices. Those concerns motivate separation of responsibilities. They do not automatically justify splitting every feature into a separate microservice: investments, cashflow, accounts, and net worth depend on related data and must remain consistent.

### Current repository snapshot

The repository has moved beyond the original baseline. As observed on 11 December 2026, it contains:

- A Next.js App Router frontend using React 19 and Tailwind CSS 4.
- A FastAPI net-worth service containing account, asset, transaction, portfolio, cashflow, category, authentication, backup, pricing, benchmark, and MCP routes.
- A separate net-worth-history service that owns daily snapshot history and recalculation work.
- A separate community service for posts, comments, and pseudonyms.
- Oracle Database for financial persistence, Redis for selected read caching, and RabbitMQ for durable recalculation messages.
- Docker Compose configuration for the services and local infrastructure.

This is a modular client-server system with selected independently deployed services, rather than the single-process monolith described in the original report. The repository README and service code are the source for this current-state summary; the PDF remains the source for the initial project rationale and academic requirements.

### Goals

1. Present a coherent view of a user’s cash, investments, and net worth.
2. Maintain traceable and accurate financial records, calculations, and historical snapshots.
3. Support multiple accounts and currencies without double-counting balances or transaction fees.
4. Make common tasks, such as recording a trade or categorizing spending, understandable and efficient.
5. Protect user-specific financial data and make access boundaries testable.
6. Keep the application maintainable through clear service boundaries, automated tests, and documented operations.

### Intended users

- **Individual users** who want a private record of their accounts and personal finances.
- **Experienced investors** who need holdings, cost lots, returns, and market context.
- **Users tracking day-to-day finances** who need cashflow categories, split payments, and period summaries.
- **Administrators or maintainers** who configure services, manage infrastructure, and investigate failures.

The system is not a bank, broker, tax-filing service, or source of guaranteed live market prices. Users remain responsible for verifying imported or externally sourced data and obtaining regulated financial or tax advice where appropriate.

### Scope boundaries

The project includes personal record keeping, calculations based on stored transactions and available prices, reporting, and data management. It does not execute trades, move money between real financial institutions, guarantee tax compliance in every jurisdiction, or guarantee real-time market data. Such capabilities would require separate integrations, legal review, and explicit product decisions.

| ID | Requirement | Acceptance evidence |
|---|---|---|
| FR-01 | Users can sign in and access only their own financial records. | Authentication tests and cross-user isolation tests cover API and database access. |
| FR-02 | Users can create, read, update, and delete accounts, assets, investment transactions, cashflows, and categories where the product permits those actions. | API tests verify valid operations, validation failures, and ownership boundaries. |
| FR-03 | Users can record investment activity such as buys, sells, dividends, deposits, withdrawals, and supported corporate actions. | Transaction tests verify persisted records and resulting balances and holdings. |
| FR-04 | Holdings and realized gains use chronological FIFO lot depletion. Purchase fees and taxes contribute to cost basis; sale charges are included in realized results without double-deducting cash. | Financial-engine tests cover multiple lots, partial sales, fees, taxes, and edge cases. |
| FR-05 | Account and portfolio values can be converted to the configured master currency. Demat valuations include cash plus securities value. | Currency and account-valuation tests check conversions and prevent double counting. |
| FR-06 | Users can review net-worth history, period changes, allocation, and portfolio performance. | Dashboard tests verify values, time ranges, chart controls, and empty/loading states. |
| FR-07 | The application calculates supported performance measures, including XIRR and time-weighted return, from the relevant transaction and valuation data. | Calculation tests use documented cashflow fixtures and known expected results. |
| FR-08 | Users can record cashflow transactions with signed inflows/outflows, multiple account payments, and multiple category line items when applicable. | Cashflow tests verify split payments, category totals, reimbursements, transfers, and validation rules. |
| FR-09 | Users can organize categories into a hierarchy and review category totals over selected periods. | Tests verify parent aggregation, category ownership, and period filtering. |
| FR-10 | Users can search transaction descriptions and filter by supported fields such as account, category, date, and transaction type. Large result sets use bounded pagination or incremental loading. | API/UI tests verify query parameters, URL state where applicable, sorting, and page boundaries. |
| FR-11 | Users can inspect cashflow summaries and visual flows between income, categories, and expenses. | Tests verify summaries and chart data for representative datasets. |
| FR-12 | Users can export and restore supported backup data, with validation and clear error feedback. | Backup tests verify round trips, rejected invalid payloads, and user isolation. |
| FR-13 | The application can obtain market prices and benchmarks from configured external providers and expose the source date of the data. | Tests cover provider failures, missing prices, and snapshot valuation fallbacks. |
| FR-14 | Approved clients can access supported MCP tools using an authenticated user token or a scoped Greenline API key. | MCP tests verify authentication, authorization, input validation, and tool results. |

### Financial integrity

- Store and calculate monetary values to two decimal places at defined currency boundaries.
- Use decimal-safe handling for persisted financial amounts and avoid floating-point drift in final monetary results.
- Process sell transactions against open lots in buy-date order (FIFO).
- Include acquisition fees and taxes in lot cost basis and sale fees and taxes in realized profit/loss.
- Do not deduct charges twice when a funded transaction’s total is already net of charges.
- Treat a demat account’s total value as cash balance plus securities value.
- Make calculation inputs, currency assumptions, and snapshot dates traceable.

### Security and privacy

- Authenticate browser/API users and authorize access per user on every relevant operation.
- Keep secrets, signing keys, database passwords, and API keys in environment configuration or a secret manager, not source control.
- Store API key hashes rather than recoverable keys and show newly generated key material only when it is created.
- Validate and constrain user input; use parameterized database operations and output encoding appropriate to the rendering context.
- Apply rate limits to sensitive authentication paths and keep audit logs useful without recording passwords, access tokens, or unnecessary financial details.
- Support privacy-conscious local hosting and the existing display-masking feature.

### Performance and capacity

- Keep page and API response times measurable; define numeric latency and throughput targets after representative load testing.
- Use pagination or incremental loading for transaction lists instead of loading unbounded histories into the browser.
- Cache only suitable read results, scope cache keys by user and query, set expiry, and invalidate affected entries after writes.
- Move expensive historical recalculation and nightly maintenance out of interactive request paths.
- Monitor database connection-pool usage, queue depth, recalculation lag, cache hit/miss rates, and external market-data latency.

### Usability and accessibility

- Use consistent navigation and page titles so a first-time user can understand where they are.
- Keep labels, dates, currencies, units, and transaction signs explicit.
- Provide useful loading, empty, validation, and error states; do not make a failed request look like a genuine zero balance.
- Keep important workflows usable at mobile and desktop widths and support keyboard navigation and visible focus.
- Do not communicate financial gain/loss solely through color; include signs or labels.
- Provide contextual help for less common actions such as transfers, dividends, and split transactions.

### Availability and recovery

- A temporary market-data or cache outage must not corrupt stored financial records.
- Background recalculation failures must be visible and recoverable through retry or a rebuild process.
- Backups and restores must be tested, not merely implemented.
- Define recovery-time and recovery-point objectives with the project owner before production commitments; no numeric objectives are set in the source report.

### Accounts and balances

Accounts are associated with a user and currency. Bank balances and demat balances are represented so that cash and securities can be valued separately and combined once. Transfers between accounts should be represented as linked movements where the product supports them, avoiding classification as income or expense twice.

### Investment transactions and FIFO

A buy creates one or more open cost lots. A sell consumes the oldest eligible open lots first. Partial sales retain the remaining quantity and cost basis. Dividends and supported corporate actions use explicit transaction types so they can be handled without corrupting quantity or cost calculations. Tests should include multiple purchases at different prices, partial sales, full liquidation, same-day ordering, fees, taxes, and currency conversion.

### Cashflow splits and categories

A cashflow entry may contain multiple account-level payments and multiple category line items. The signed total of payments and the signed total of categorized items must agree according to the product’s validation rules. Reimbursements and adjustments must preserve their sign. Category parent totals are derived from child items and must not be added again to the grand total.

### Currency and valuation dates

Every amount should retain its source currency and date. Conversion to a master currency uses the configured rate source and date rule. Historical snapshots use prices available on or before the snapshot date rather than a future price. When a price is missing, the UI and calculation policy should make the fallback visible and testable.

### Net-worth history

Financial changes can trigger user-specific recalculation. The history service maintains daily snapshots, handles backfills/rebuilds, and supports reconciliation with legacy history where configured. Snapshot reads should identify their date and currency basis so the dashboard does not present stale data as live.

## Project Architecture

### Monolith Architecture (Original Baseline)

A monolith packages frontend, API, calculations, and storage integration as one deployable application. It is simple to start, run, and debug. It remains a reasonable choice for a small prototype. As the feature set and data volume grow, tight coupling can make tests and releases broader than necessary and can make scaling one workload require scaling the whole application.

### Client-Server Architecture (Option 1, Chosen)

The browser communicates with a documented API. The frontend, API, persistence layer, and selected background services have clear responsibilities. Financial records remain under relational integrity and ownership checks. This allows frontend and backend development to proceed independently while preserving consistent calculations and account relationships.

This is the best fit for the project because it addresses the original coupling problem without fragmenting tightly related financial data across many independently owned databases.

### Microservices Architecture (Option 2)

Separate services for accounts, investments, cashflow, categories, and net worth could be deployed and scaled independently. However, these areas share transaction and balance invariants. Splitting them too early would add network failure modes, distributed consistency work, deployment overhead, and operational complexity. The project should create a new service only when a clear ownership, scaling, security, or release-boundary need justifies it.

### Current Greenline Architecture

```mermaid
flowchart LR
    Browser[Browser] --> Web[Next.js frontend]
    Web -->|HTTPS REST / JSON| API[FastAPI net-worth API]
    Web -->|sign-in| Auth[Auth0]
    API -->|verify user token| Auth
    API --> Oracle[(Oracle financial data)]
    API --> Redis[(Redis selected read cache)]
    API --> Community[Community service]
    API --> History[Net-worth history service]
    API -->|after financial commit| Queue[(RabbitMQ recalculation queue)]
    Queue --> Worker[History worker]
    Worker --> HistoryDB[(Oracle history schema)]
    History --> HistoryDB
    Scheduler[Scheduled jobs] --> API
    Scheduler --> Yahoo[Yahoo Finance data]
    MCP[MCP clients] -->|scoped token or API key| API
```

The diagram is a logical view, not a complete deployment topology. In production, network boundaries, TLS termination, secrets, database access, service health checks, and worker counts must match the deployment environment.

### Asynchronous Consistency Boundary

The net-worth API commits a financial change and then publishes a recalculation message. The history worker rebuilds the affected user’s snapshots and invalidates snapshot cache entries. A nightly rebuild provides a reconciliation path. The current repository documentation notes there is no transactional outbox between the database commit and message publish; a broker outage can therefore delay a recalculation until recovery or the nightly rebuild. This is a known reliability risk to monitor and a candidate for an outbox if stronger delivery guarantees become necessary.

## Technology Stack

| Layer | Current technology | Responsibility |
|---|---|---|
| Web client | Next.js 16, React 19, TypeScript, Tailwind CSS 4 | Responsive pages, charts, forms, and API consumption. |
| Core API | FastAPI, Python 3.11, SQLAlchemy async, Pydantic | Authenticated finance routes, validation, calculation orchestration, and persistence. |
| History API/worker | FastAPI and Python service | Daily net-worth history, recalculation processing, scheduled rebuild and comparison. |
| Community API | Separate FastAPI service | Posts, comments, and pseudonym-related endpoints. |
| Relational storage | Oracle Autonomous Database / Oracle 23ai Free for local development and tests | Transactional financial data and snapshot history schema. |
| Cache | Redis 7 | Selected read-response caching with expiry and invalidation. It is not the source of truth. |
| Background messaging | RabbitMQ 3.13 | Durable history recalculation messages and retry/dead-letter handling. |
| Identity | Auth0 plus application token/API-key support | Authentication and user identity for web/API and MCP access. |
| Market data | yfinance/Yahoo Finance integration | Price and benchmark inputs, subject to provider availability and data freshness. |
| Scheduling | APScheduler | Nightly synchronization and history maintenance tasks. |
| Local deployment | Docker and Docker Compose | Repeatable development and local service orchestration. |
| Verification | Pytest, Vitest, Playwright, ESLint, TypeScript | Backend, frontend, browser-flow, static, and type verification. |

Kubernetes, a dedicated load balancer, automatic cloud scaling policy, and numeric production service-level objectives are not asserted as existing features by this plan. They require separate operational evaluation.

## Implementation Strategy

The original report listed five phases: basic frontend/backend, authentication and multi-user support, query optimization, Docker/CI-CD, and load balancing/autoscaling. The first four areas are partly or substantially represented in the current repository. The following roadmap updates that sequence; precise completion dates and resource estimates remain to be agreed.

| Phase | Focus | Deliverables and exit checks |
|---|---|---|
| 1. Core finance experience | Accounts, transactions, holdings, cashflow, categories, and overview. | Main workflows work end to end; calculation and data-integrity tests pass. Most of this capability is present in the repository. |
| 2. Identity and data isolation | Auth0/app authentication, user ownership, API/MCP authorization. | Cross-user access tests pass; key lifecycle and sign-in failures are handled. Current implementation exists and requires continued security verification. |
| 3. History and performance | Daily snapshots, background recalculation, Redis caching, bounded transaction reads. | Recalculation lag is observable; cache invalidation and paging have coverage; historical results reconcile. Current services exist; reliability and performance should be measured. |
| 4. Quality and operational readiness | Responsive UX, accessibility, backups, logs, health checks, CI, and recovery procedures. | Release checklist, tested restore, documented secrets/configuration, and automated checks pass. Confirm CI/deployment coverage with maintainers. |
| 5. Scale based on evidence | Add workers/replicas or a load balancer when measured demand requires them. | Load tests identify bottlenecks; database connections and background queues remain within agreed limits; rollback and recovery are documented. Autoscaling is a future decision, not an assumed current capability. |

A small team can divide work by bounded responsibility: frontend and accessibility; financial calculations and API; data/migrations and history; infrastructure/security; and test/acceptance coordination. For a smaller team, individuals can hold multiple responsibilities, but each financial rule should have an owner and independent review.

## Data consumption from a REST API

### API organization

The current core service exposes versioned routes under `/api/v1`. Resource groups include authentication, accounts, assets, transactions, portfolio, prices, benchmarks, backup, categories, cashflow, settings, discrepancies, snapshots, community proxy, and MCP. The community service exposes its own versioned post, comment, and pseudonym routes.

The browser uses an API client to send JSON requests. User-specific routes require valid authentication. API schemas should define required fields, optional fields, date/currency formats, paging parameters, response shapes, and error behavior. OpenAPI documentation is available from the FastAPI application for development and integration.

### Request and response behavior

- Use the HTTP method that matches the operation: `GET` for reads, `POST` for creation/actions, `PUT` or `PATCH` for updates, and `DELETE` for deletion.
- Return a consistent success representation and appropriate status code.
- Reject malformed or semantically invalid financial records before committing them.
- Distinguish unauthenticated, unauthorized, missing, conflicting, invalid, and unexpected server errors. Avoid returning internal stack traces or secrets to clients.
- Include pagination metadata for large result sets and use stable sorting, such as most recent transaction first, with a tie-breaker.
- Keep user-selected filters in query parameters when appropriate so a result can be refreshed or shared within the same authorization boundary.

### Caching

Redis is used for selected read paths, including paginated cashflow results. The current cashflow cache uses an expiry and mutation paths invalidate affected user data. Cache design must continue to:

1. include user identity and relevant filters in keys;
2. avoid caching sensitive responses across users;
3. make the database authoritative;
4. invalidate after committed writes; and
5. tolerate Redis being unavailable by serving from the data store where practical.

The existence of Redis does not mean every API read is cached. Cache coverage and TTLs should be documented per endpoint and evaluated with measurements.

## Advanced search and filter mechanisms

The user should be able to filter transaction data by applicable account, category, date range, and transaction type, and search descriptions. The interface should keep applied filters visible, offer a clear reset action, and explain when the result set is empty. Query state should be reflected in the URL for pages where refreshable filtering is supported.

For large histories, the API must bound page size and return stable ordering and total/continuation metadata. The frontend should load incrementally or paginate without duplicating records, losing filters, or resetting to an unexpected date range. Search and filtering must be scoped to the current user at the API/query layer, not only hidden in the UI.

## Usability and user experience

Greenline uses a persistent left navigation on larger screens and a mobile navigation pattern. Page titles, section headings, and action placement should make route context clear. Key financial values should use tabular numerals and explicit currency formatting. Negative values should have a sign or label in addition to color.

Data-entry forms should use descriptive labels, sensible defaults, inline validation, and confirmation for destructive actions. Loading, no-data, partial-failure, and retry states should be distinct. Charts should provide text summaries or accessible labels and retain an equivalent numeric legend or table. All interactive controls should be reachable by keyboard, show focus, and expose accessible names. Responsive layouts should be reviewed at representative desktop and phone widths.

## Code quality and design patterns

### Maintainability and testability

- Keep API routing, validation, business calculations, persistence, and external adapters in identifiable modules.
- Use consistent names and error handling and document non-obvious financial rules near their tests and implementation.
- Use automated tests at calculation, service, API, component, and end-to-end levels.
- Keep migrations and background jobs observable, repeatable, and safe to retry where possible.

1. **Calculation tests:** FIFO lot ordering, fees and taxes, multicurrency conversion, account totals, XIRR/TWR edge cases, and snapshot date boundaries.
2. **Database/service tests:** migrations, transaction rollback, user isolation, schema permissions, history rebuilds, queue retries, and cache invalidation.
3. **API tests:** authentication, authorization, CRUD validation, pagination boundaries, stable sorting, error responses, and external-provider failures.
4. **Frontend tests:** forms, currency display, filters, URL state, responsive layouts, empty/loading/error states, keyboard focus, and chart controls.
5. **End-to-end tests:** representative journeys from sign-in through account setup, recording a trade/cashflow, and checking the resulting overview.
6. **Operational checks:** container health, startup/shutdown, service dependency failure, restore from backup, nightly rebuild, and queue backlog recovery.

The project should publish measurable targets only after baseline measurement. Suggested metrics include p50/p95 response times, error rate, snapshot recalculation delay, cache hit ratio, queue age, and restore duration. Numeric targets are a project-owner decision and are not invented here.

- Keep API routing, validation, business calculations, persistence, and external adapters in identifiable modules.
- Use consistent names and error handling and document non-obvious financial rules near their tests and implementation.
- Use automated tests at calculation, service, API, component, and end-to-end levels.
- Keep migrations and background jobs observable, repeatable, and safe to retry where possible.

## Application security

### Authentication and authorization

Auth0 provides the external identity flow. Backend services validate access tokens and map them to local user identities. Local application authentication is also present in the repository for supported environments. Every data operation must apply ownership filters and service/database permissions; authentication alone is not sufficient authorization.

MCP access supports authenticated tokens and scoped Greenline API keys. Keys should be revocable, stored as hashes, and limited to the user and tool permissions granted. Authentication endpoints use rate limiting. Token and key material must never appear in logs.

### Data protection

- Use TLS for network connections outside a trusted local development environment.
- Keep Oracle, Redis, RabbitMQ, Auth0, and service credentials out of source control.
- Grant each service only the database/schema permissions it requires.
- Avoid logging full financial payloads or personally identifiable details unless operationally necessary and protected.
- Encrypt and access-control backups; periodically test restoration.
- Treat benchmark and market-data provider credentials/terms separately from user financial records.

### Threats and mitigations

| Threat | Mitigation |
|---|---|
| Cross-user data disclosure | Per-user authorization filters, database permissions/RLS where configured, and cross-user tests. |
| Forged or expired tokens | Signature, issuer, audience, and expiry validation; key refresh and rejection tests. |
| Brute-force login/key abuse | Rate limits, revocation, strong secrets, and monitoring. |
| SQL injection | ORM/parameterized queries, input validation, and adversarial tests. |
| Stored or reflected XSS | Contextual output encoding, safe Markdown/link handling, and upload/URL validation. |
| Lost or delayed recalculation message | Queue monitoring, retries/dead-letter handling, nightly rebuild, and evaluate a transactional outbox. |
| Secrets exposed in logs or backups | Redaction, least-privilege access, encrypted backup storage, and retention rules. |
| Stale or incorrect third-party prices | Store source/date, validate values, expose freshness, and test provider failure paths. |

Security review should include authentication boundaries, object-level authorization, backup/export handling, browser storage, community content, MCP tools, dependency updates, and production configuration.

## Conclusion

Greenline addresses the fragmentation of personal finance data by combining account balances, investment activity, cashflow, categories, and net-worth history in one user-specific application. Its architecture has evolved from the monolithic baseline in the original report to a client-server system with selected services for history and community features.

The most important success criteria remain trustworthy calculations, clear traceability, safe user isolation, and an interface that makes the data understandable. Further scaling should follow measurement rather than assumption. A modular architecture, robust tests, observable background work, verified backups, and clear user feedback provide a practical path to grow the application without sacrificing financial integrity.

### Risks, assumptions, and open decisions

|---|---|---|
| Financial calculation or source-data error | Incorrect balances or user decisions. | Preserve source transactions, test calculation rules, show valuation dates, and make recalculation auditable. |
| External price provider unavailable or stale | Portfolio values may be incomplete or old. | Surface freshness, retain last known valid data where appropriate, and never imply it is live. |
| Database commit succeeds but queue publish fails | Snapshot history can lag. | Monitor and reconcile nightly; evaluate transactional outbox semantics if the risk is unacceptable. |
| Growing transaction/history volume | Slow pages and expensive recalculation. | Measure query plans, paginate, batch work, and scale services based on evidence. |
| Too many service boundaries | More network and deployment failure modes. | Keep domain services cohesive and split only for clear ownership or scaling needs. |
| “To Be Peppermint” versus “Greenline” naming | Confusion in academic/project materials. | Confirm whether “To Be Peppermint” is the team name or former product name before final submission. |
| Production scaling and availability targets | Cost and architecture depend on expected users and workload. | Agree user/load estimates, hosting model, RTO/RPO, and latency targets before selecting autoscaling infrastructure. |
| Compliance and tax-jurisdiction claims | Incorrect claim of regulated or tax-compliant output. | Describe Greenline as a tracking tool unless jurisdiction-specific review validates stronger claims. |

### Glossary

- **Cost basis:** The recorded acquisition cost of an investment lot, including applicable purchase charges.
- **XIRR:** An annualized return calculation for cashflows occurring on irregular dates.
- **TWR:** Time-weighted return, designed to reduce the effect of external deposits and withdrawals on measured investment performance.
- **Net-worth snapshot:** A dated calculation of assets and balances used to show a historical point in time.
- **Master currency:** The currency selected for consolidated reporting and display.
- **Cache invalidation:** Removing a cached result after source data changes so a later read can obtain current data.
- **MCP:** Model Context Protocol; a standardized way for an approved AI client to call tools exposed by a server.

### Source basis

- Greenline `README.md`, service source, and `docker-compose.yml`, inspected 11 December 2026: current implementation and deployment topology. Future recommendations and unmeasured targets are labeled as such rather than presented as completed features.
