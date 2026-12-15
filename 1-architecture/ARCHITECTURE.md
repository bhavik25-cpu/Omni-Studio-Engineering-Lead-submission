# Architecture

## Context
The demo implements a tenant-scoped staff request and manager decision workflow. Each request belongs to exactly one tenant and one staff location.

## Components
- FastAPI HTTP boundary and request validation (`app/main.py`).
- In-memory tenant/user registry for local demonstration.
- Request store keyed by `(tenant_id, request_id)`.
- Idempotency store keyed by `(tenant_id, idempotency_key)`.
- In-memory notification event list, scoped by tenant.

## Trust boundaries
Tenant and user headers are demo identity inputs only. A production deployment must replace them with verified authentication claims, derive tenant identity server-side, and enforce authorization on every object lookup. Client-supplied tenant identifiers must never be trusted as authorization.

## Data flow
1. Staff identity is resolved and role-checked.
2. IANA timezone and local wall time are validated before persistence.
3. Request is created in the caller's tenant and location.
4. A manager decision is authorized against role, tenant, and location.
5. An idempotency key prevents duplicate decision side effects.

## Production architecture
Use PostgreSQL with tenant-aware constraints and transactions; an outbox table written in the same transaction as the decision; a worker with bounded exponential retry and dead-letter handling; an authenticated identity provider; structured audit events; metrics/tracing; and secrets management. The current in-memory demo is not production infrastructure.