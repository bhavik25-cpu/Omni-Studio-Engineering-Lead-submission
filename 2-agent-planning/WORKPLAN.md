# Workplan

| ID | Work package | Deliverable | Depends on |
|---|---|---|---|
| WP01 | Requirement extraction | Traceability matrix | Assignment |
| WP02 | Domain model | Tenant, user, location, request model | WP01 |
| WP03 | API contract | Endpoint and error contract | WP02 |
| WP04 | Tenant isolation | Tenant-scoped access rules | WP02 |
| WP05 | Role authorization | Staff/manager permissions | WP02 |
| WP06 | Location authorization | Manager-to-location checks | WP05 |
| WP07 | Time handling | IANA timezone validation | WP03 |
| WP08 | Request lifecycle | Create and decision transitions | WP03-WP07 |
| WP09 | Idempotency | Duplicate decision protection | WP08 |
| WP10 | Notifications | Outbox, retries, dead-letter design | WP08-WP09 |
| WP11 | Test suite | Eight scenario coverage | WP04-WP10 |
| WP12 | Security review | Threat model and findings | WP11 |
| WP13 | Operational readiness | Runbook, metrics, deployment plan | WP12 |
| WP14 | Independent QA | Test report and release recommendation | WP13 |

This is a proposed plan, not evidence that separate agents executed these packages. Actual ownership, timestamps, branches, and session logs must be recorded from real work.