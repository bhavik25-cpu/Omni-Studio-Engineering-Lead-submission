# Decisions and trade-offs

| ID | Decision | Alternatives considered / rationale | Status |
|---|---|---|---|
| ADR-001 | Use FastAPI for the demo API | A small typed HTTP surface with generated OpenAPI was preferred for a focused Python thin slice. A production framework choice is not implied. | Implemented |
| ADR-002 | Use IANA timezone names per location | Fixed UTC offsets were rejected because they cannot represent daylight-saving transitions or future rule changes. Ambiguous and nonexistent local times are rejected rather than guessed. | Implemented; core DST cases tested |
| ADR-003 | Enforce tenant and location scope in API operations | Client-supplied tenant override was rejected. The demo resolves a local principal from seeded identities and checks tenant, role and assigned location at the API boundary. Header identity is only a test stub. | Implemented in demo; production auth remains open |
| ADR-004 | Make request decisions idempotent | Repeated decisions must not repeat side effects. The demo deduplicates decisions in memory; durable idempotency storage is required in production. | Implemented in demo |
| ADR-005 | Separate notification delivery from the business decision | A delivery failure must not roll back an approved/rejected request. The demo records failed delivery as retryable. A transactional outbox plus durable worker is the production direction; it is not implemented here. | Demo behavior tested; production design proposed |
| ADR-006 | Do not fabricate parallel-agent evidence | No Claude Code or equivalent multi-session runtime was available in this workflow. Invented timestamps, worktrees, agent commits or QA logs would misrepresent execution. | Applied; requirement gap disclosed |
| ADR-007 | Keep Appendix C review separate from changing the supplied exercise | The task asks for a review decision and actionable feedback. The supplied diff and description were reviewed; the exercise repository was not modified, and its claimed test run was not independently reproduced. | Review documented; reproduction open |

## Evidence and review judgment

- CI evidence is recorded in [Build evidence](../3-build/EVIDENCE.md): two latest checked runs each report 10 passing tests and one non-blocking deprecation warning.
- The supplied Appendix C change set was assessed as **request changes / do not merge**; see [Review](../4-review/REVIEW.md).
- The demo's in-memory state, header-based identity and simulated notification transport are deliberate scope limits, not production guarantees.
- No separate implementation-agent sessions or independent QA-agent session were executed. The planning documents define proposed work packages and interfaces, not completed parallel work.

## Open questions for the evaluator / product owner

1. Will Rohan accept an evaluator-approved alternative to the required three concurrent implementation-agent sessions and separate QA-agent session, given the available tooling?
2. Which production identity provider and verified claims should supply tenant, role and location assignments?
3. Which database and transaction boundary should own request state, idempotency records and outbox events?
4. Which notification provider, retry/backoff limits, dead-letter policy and delivery-retention requirements apply?
5. What audit, privacy, data-retention and operational SLO requirements must be met before production use?

## AI contribution and human judgment

AI assistance was used to draft and refine the demo implementation, tests and documentation. Human review is still required for product assumptions, security boundaries, deployment architecture and final acceptance. No claim is made that an independent human QA pass or the required parallel agent workflow occurred.
