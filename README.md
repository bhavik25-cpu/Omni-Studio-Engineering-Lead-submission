# Omni Studio — Engineering Lead Take-Home

**Assessment context:** November 2026. This repository is private.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Run tests with `PYTHONPATH=. pytest -q`. OpenAPI docs: http://127.0.0.1:8000/docs

## Demo identities
Send `X-Tenant-Id` and `X-User-Id` headers for the local identity stub. Identities, roles, location assignments and time zones are loaded from `fixtures/solution-architect/seed.json`. These headers are not production authentication; replace them with verified auth claims before deployment.

## Submission map
- `fixtures/solution-architect/brief.md` and `seed.json`: Appendix A/B source fixtures.
- `1-architecture/`: architecture, repository structure and agent rules.
- `2-plan/`: 14 work packages, dependency DAG, scaling plan and three agent briefs.
- `app/` and `tests/`: FastAPI thin slice and automated acceptance tests.
- `3-build/EVIDENCE.md`: CI evidence, test scenarios and limitations.
- `4-review/REVIEW.md`: Appendix C source PR review and ranked findings.
- `5-decisions/DECISIONS.md`: decisions, trade-offs, risks and open questions.
- `SCORECARD.md`: conservative provisional self-assessment.
- `SUBMISSION-CHECKLIST.md`: final evidence and handoff checklist.
- `logs/`: orchestration disclosure, AI-session export note and Rohan access request.
- `.github/workflows/tests.yml`: CI test workflow.

## Verification status
The latest verified implementation CI runs are:
- [Run #23](https://github.com/bhavik25-cpu/Omni-Studio-Engineering-Lead-submission/actions/runs/49594562904): **10 passed, 1 warning in 0.37s**.
- [Run #22](https://github.com/bhavik25-cpu/Omni-Studio-Engineering-Lead-submission/actions/runs/49594544128): **10 passed, 1 warning in 0.45s**.

Both runs were checked against implementation commit `ab6aece2d426b5a81b2ef806989e307da60f3aa3`, before the subsequent documentation-only cleanup commits. Runtime: Python 3.12.16. The warning is a Starlette/httpx TestClient deprecation notice; it did not fail either run. Documentation updates do not change application code or tests; the branch CI should still be checked after the final documentation commits.

## Important remaining limits
This is a local demo, not production infrastructure. State is in-memory and resets on process restart. The identity headers are a test stub, not trusted authentication. Notification delivery is simulated and locally retryable for the tested failure path; durable transactional outbox storage, worker retry/backoff, dead-letter handling and provider idempotency remain production work.

Three concurrent implementation-agent sessions and a separate QA-agent session have **not** been executed in this environment. No fake timestamps, worktrees, transcripts or agent logs are included. See `logs/ORCHESTRATION.md` and `logs/AI-SESSION-EXPORTS.md`. Part 3 should not be represented as fully compliant unless Rohan approves an alternative evidence route or the required sessions are genuinely run.

The assignment handoff asks for a private repository link, access confirmation, actual total working time and setup notes to rohan@plentum.com. Enter only the real working time and confirm recipient access before sending; this repository does not claim that an email has been sent.
