# Scaling and reliability

## Current demo limits
The application stores all state in process memory. It is single-process, non-durable, non-concurrent-safe, and loses state on restart. It is suitable only for local evaluation.

## Target design
- PostgreSQL as source of truth, with tenant_id included in keys and every query.
- Transactional outbox for notification events; workers claim rows using leases/`SKIP LOCKED`.
- Exponential retry with jitter, maximum attempts, dead-letter queue, and operator replay.
- Unique constraints on `(tenant_id, idempotency_key)` and request transition version.
- Stateless API replicas behind a load balancer; shared database and queue.
- IANA timezone names stored alongside UTC instants and original local input for audit.
- Rate limits per tenant/user; bounded payloads; request IDs and structured logs.
- Metrics: request latency/error rate, authorization denials, queue age, retry count, dead-letter count.

## Failure handling
Persist decision and outbox event atomically. A worker retries delivery without repeating the decision transaction. Consumers should deduplicate by event ID. Alert on oldest pending event and dead-letter growth.