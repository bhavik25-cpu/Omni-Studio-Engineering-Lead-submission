# Evidence

## Local execution

Command run in the build environment:

```bash
python -m pytest -q
```

Actual result:

```text
........                                                                 [100%]
8 passed in 0.35s
```

## Covered scenarios
1. Staff request creation and notification event recording.
2. Tenant-scoped menu and notification visibility.
3. Staff cannot approve.
4. Manager from another location cannot approve (cross-tenant request resolves as not found).
5. Missing identity is rejected.
6. Ambiguous America/New_York fall-back wall time is rejected.
7. Repeated approval with the same idempotency key returns the prior result without adding another notification event.
8. Notification records are tenant-scoped.

## Important qualification
These are eight local tests against the in-memory demo. They do **not** prove durable notification delivery/retry, real authentication, production database isolation, load behavior, or all possible timezone transitions. No separate QA agent run or three independent implementation-agent sessions are claimed. Capture fresh logs and CI results after cloning and running the repository in the evaluator's environment.