# Dependency graph

```mermaid
flowchart TD
 WP01[WP01 Requirements] --> WP02[WP02 Domain]
 WP02 --> WP03[WP03 Identity]
 WP02 --> WP07[WP07 Time]
 WP03 --> WP04[WP04 Tenant isolation]
 WP03 --> WP05[WP05 Role policy]
 WP05 --> WP06[WP06 Location policy]
 WP04 --> WP08[WP08 Request API]
 WP06 --> WP08
 WP07 --> WP08
 WP08 --> WP09[WP09 Idempotency]
 WP08 --> WP11[WP11 Recipient resolver]
 WP09 --> WP10[WP10 Outbox and retry]
 WP11 --> WP10
 WP10 --> WP12[WP12 Integration tests]
 WP12 --> WP13[WP13 Security and observability]
 WP13 --> WP14[WP14 Release gate]
```

Parallel lanes after WP02: identity/time/domain contracts; tenant/role/location policies; independent API contract tests. Join at WP08, then idempotency/recipient/outbox, then QA and human release gate. The three-agent slice uses non-overlapping owned folders and a shared contract freeze.
