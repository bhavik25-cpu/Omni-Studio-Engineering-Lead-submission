# Code review

## Review status
This is a self-review of the submitted demonstration code, not an independent review of the original PR diff. No PR number or independent reviewer session is represented here.

## Findings
- **Critical — demo identity headers are not authentication.** Anyone able to call the API can assert a known user header. Replace with verified identity claims before deployment.
- **High — in-memory state is not durable or concurrency-safe.** Use database transactions and constraints.
- **High — notification delivery is not implemented.** Current code records notification events only; it does not call a provider or implement retry/outbox semantics.
- **Medium — caller can supply request_id.** Production should use server-generated IDs or explicitly scoped idempotency keys with validation.
- **Medium — no audit trail or rate limiting.** Add append-only audit events and per-tenant limits.
- **Medium — timezone handling needs broader transition tests.** Current test covers a fall-back ambiguous New York time; add nonexistent spring-forward times and representative zones.

## Recommendation
Do not deploy to production. The repository is a runnable local demo for review only. Production approval requires authentication, persistence, durable notifications/retries, concurrency tests, security review, and independent QA.