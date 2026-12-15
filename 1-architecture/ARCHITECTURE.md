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

## Module contracts and failure behavior

| Module | Input | Output / invariant | Failure behavior |
|---|---|---|---|
| Identity adapter | Demo tenant/user headers | Trusted local principal validated against Appendix B | Missing, unknown, cross-tenant or invalid role → 403 |
| Location/time resolver | Principal, location ID, local wall time | Location must belong to tenant and principal assignment; UTC instant + IANA zone | Unknown location → 404; unauthorized assignment → 403; DST fold/gap → 422 pending clarification |
| Request service | Principal and request payload | Tenant/location-bound request in pending state | Duplicate ID from another creator → 409; non-pending transition → 409 |
| Decision policy | Principal, request, decision, idempotency key | Only assigned-location manager can decide pending request | Wrong role/location → 403; unknown tenant-scoped request → 404 |
| Recipient resolver | Request tenant and location | Only managers assigned to that exact location | Empty recipient set is visible as no approval alert; never fall back to global list |
| Notification adapter | Outbox event and destination | Per-recipient sent/failed state and attempt count | Provider/destination failure is retained; retry does not repeat business transition |

## State machines

Request:
`pending → approved` or `pending → rejected`. No transition is allowed from an already decided state. A repeated idempotency key returns the stored decision result; a different key after the state transition returns 409 without a new event.

Notification:
`pending → sent` or `pending → failed`; a failed notification may be retried after the destination is enabled. Each retry increments attempts. A sent notification is terminal and retry is a no-op.

## Time-zone and notification details

Appendix B's location registry is authoritative: A1 and B1 use Asia/Kolkata, A2 uses America/New_York, and A3 uses Europe/London. Persist UTC instant plus IANA zone; do not infer the zone from tenant or user locale. Notifications are minimal and include request ID and current status only. Do not log credentials, full guest details, or raw notification destinations.

## Operational failure modes

- API process restart loses in-memory requests, idempotency keys and notification attempts. Production must use durable transactional storage.
- Worker/provider outage must not roll back a manager decision; durable outbox entries remain retryable.
- Duplicate callbacks/retries must be idempotent at both application and provider boundaries.
- DST ambiguity is a validation error requiring human clarification, not a guessed offset.
- Authentication provider outage fails closed; never accept caller-supplied tenant/role as fallback.
- Configuration is loaded from secret management in production; log only safe configuration metadata.
