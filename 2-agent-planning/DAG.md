# Dependency DAG

```mermaid
graph TD
  A[WP01 Requirements] --> B[WP02 Domain model]
  B --> C[WP03 API contract]
  B --> D[WP04 Tenant isolation]
  B --> E[WP05 Role authorization]
  E --> F[WP06 Location authorization]
  C --> G[WP07 Time handling]
  D --> H[WP08 Request lifecycle]
  F --> H
  G --> H
  H --> I[WP09 Idempotency]
  I --> J[WP10 Notifications and outbox]
  J --> K[WP11 Tests]
  K --> L[WP12 Security review]
  L --> M[WP13 Operational readiness]
  M --> N[WP14 Independent QA]
```