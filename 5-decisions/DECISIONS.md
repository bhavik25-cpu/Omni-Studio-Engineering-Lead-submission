# Decisions

| ID | Decision | Rationale | Status |
|---|---|---|---|
| ADR-001 | Use FastAPI for the demo API | Small typed HTTP surface and OpenAPI support | Implemented |
| ADR-002 | Use IANA timezone names | Avoid fixed-offset assumptions and preserve DST rules | Implemented with limited tests |
| ADR-003 | Scope records by tenant and location | Enforce data isolation and manager authority | Demo implementation; production identity gap remains |
| ADR-004 | Use idempotency key for decisions | Avoid repeated decision side effects | In-memory demo only |
| ADR-005 | Use transactional outbox in production | Durable retry independent of approval transaction | Proposed, not implemented |
| ADR-006 | Keep AI-agent evidence truthful | Do not invent sessions or commits | Applied |

## Open decisions
Confirm the exact assignment acceptance criteria and whether the evaluator accepts a documented alternative to separate agent sessions. Select production identity provider, database, notification provider, retry policy, and retention requirements.