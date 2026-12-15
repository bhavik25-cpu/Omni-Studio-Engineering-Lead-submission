# Agent brief 03 — Notification outbox

**Mission:** implement idempotent notification events with visible failure and retry.

**Own:** notification/outbox module and tests. Do not change request authorization.

**Contract:** decision state transition and outbox event are atomic; recipients are resolved by tenant + location + role; requester receives status update; duplicate identical decision creates no second event; failed destination remains visible and retryable after enablement without repeating state transition.

**Acceptance:** disabled manager destination produces failed/pending delivery; enabling destination and retrying delivers once; retry does not mutate request state or create a second approval event; no cross-tenant recipients; bounded retry metadata and safe error logging. Commit on your branch and report actual test output.
