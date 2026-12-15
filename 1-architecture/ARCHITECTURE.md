# Architecture

## Context and source of truth

The local demo implements a tenant-scoped staff booking-change request and manager decision flow. Appendix B is loaded from `fixtures/solution-architect/seed.json`; it is the source of truth for tenants, users, assigned locations, notification destinations, and each location's IANA time zone.

## Components

- FastAPI HTTP boundary and request validation: `app/main.py`.
- Local test identity resolver: validates `X-Tenant-Id` and `X-User-Id` against the seed fixture. These headers are not production authentication.
- Location registry: location ownership and IANA time zone are read from Appendix B.
- Request store: in-memory dictionary keyed by `(tenant_id, request_id)`.
- Idempotency store: in-memory dictionary keyed by `(tenant_id, request_id, idempotency_key)`.
- Notification outbox stub: in-memory records with recipient, tenant, location, event, status, attempt count, and a minimal payload.
- Delivery retry endpoint: retries a failed/pending notification without re-running the request state transition.

## Trust boundaries and authorization

Tenant identity is derived from the authenticated test identity header pair and checked against the fixture. Request bodies do not accept a tenant field. Staff can create requests only for locations assigned to them and can view only their own requests. Managers can decide or retry notifications only for locations explicitly assigned to them. All request and notification lookups are tenant-scoped.

## Request state and notification behavior

A request starts as `pending`; only a pending request can transition to `approved` or `rejected`. A repeated idempotency key replays the original result; a second decision with a different key receives 409 and causes no additional notification. Notification delivery is separate from the state transition: failed delivery remains visible and can be retried without changing the request state again.

## Time handling

The location's named IANA zone is authoritative. The API accepts a local wall-clock value without an offset, rejects ambiguous and nonexistent times, and stores both the UTC instant and the named zone. It never applies a global default offset.

## Production architecture

Replace in-memory stores with PostgreSQL transactions and a durable outbox written atomically with the request decision. A worker should perform bounded exponential retry, dead-letter handling, and provider-level idempotency. Replace the local identity stub with verified authentication claims, add audit events/metrics/tracing, and load secrets from a secret manager. Never log secret values. The current demo is local-only, not production infrastructure.
