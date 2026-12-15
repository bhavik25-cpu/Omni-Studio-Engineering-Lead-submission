# Workplan — 100-agent operating model

The packages below are independently owned contracts; the current three-agent/QA execution is **planned, not executed**.

| ID | Package | Interface / output | Acceptance tests | Depends on |
|---|---|---|---|---|
| WP01 | Requirements | Traceability matrix | Every client rule maps to code/test | — |
| WP02 | Domain | Tenant, Location, User, Request | Tenant/location invariants | WP01 |
| WP03 | Identity | Authenticated principal adapter | Missing/invalid principal denied | WP02 |
| WP04 | Tenant isolation | Tenant-scoped repository | Cross-tenant read/write denied | WP02,03 |
| WP05 | Role policy | Staff/manager policy | Staff decision denied | WP03 |
| WP06 | Location policy | Manager assignment policy | Wrong-location decision denied | WP05 |
| WP07 | Time service | Local-time-to-instant contract | DST gap/fold rejected absent clarification | WP01 |
| WP08 | Request API | Create/list/decision endpoints | Happy path and invalid transitions | WP02-07 |
| WP09 | Idempotency | Decision key store | Repeated identical decision has one effect | WP08 |
| WP10 | Notification outbox | Event + delivery state | Failed delivery visible/retryable | WP08,09 |
| WP11 | Recipient resolver | Tenant/location recipient set | No cross-tenant or cross-location recipients | WP02,03,06 |
| WP12 | API integration tests | Scenario suite | All eight required scenarios pass | WP04-11 |
| WP13 | Observability/security | Audit, redaction, limits | No secrets/PII leakage; audit assertions | WP03-12 |
| WP14 | Release/QA | Reproducible test report | Two QA passes + human gate | WP12,13 |

## Merge protocol
One package per branch/worktree; CODEOWNERS by domain; freeze shared contracts before parallel work; merge only green unit/contract tests; serialize migrations and API schema changes; rebase short-lived branches; require two reviewers for auth/tenant/outbox changes. Never resolve semantic conflicts by accepting both sides blindly.

## Human engineers
H1 owns architecture, threat model and final merge; H2 owns domain/API and data migrations; H3 owns integrations, observability and release. Agents implement bounded packages; humans approve security-sensitive decisions.
