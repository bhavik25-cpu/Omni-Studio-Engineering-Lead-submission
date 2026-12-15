# Agent working rules

1. Read the assignment and appendices before implementation; do not invent requirements.
2. Work only in the assigned branch/worktree and do not overwrite another agent's files.
3. Keep changes scoped to the assigned work package; document assumptions and open questions.
4. Never fabricate test output, agent sessions, commits, approvals, or evidence.
5. Add tests for every behavior change and run the exact documented commands.
6. Enforce tenant isolation and server-derived authorization; reject ambiguous local times.
7. Use idempotency for externally visible side effects.
8. Do not add credentials, secrets, real customer data, or private logs to Git.
9. Report files changed, commands run, actual results, risks, and handoff status.
10. QA must independently review and execute tests; implementation authors cannot self-certify QA.