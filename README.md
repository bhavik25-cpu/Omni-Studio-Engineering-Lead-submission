# Omni Studio — Engineering Lead Take-Home

**Assessment context:** November 2026. This repository is private.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
``
Run tests with `pytest -q`. OpenAPI docs: http://127.0.0.1:8000/docs

## Demo identities
Send `X-Tenant-Id` and `X-User-Id` headers for the local identity stub. Identities, roles, location assignments and time zones are loaded from `fixtures/solution-architect/seed.json`. These headers are not production authentication; replace them with verified auth claims before deployment.

## Submission map
- `fixtures/solution-architect/brief.md` and `seed.json`: Appendix A/B source fixtures.
- `1-architecture/`: architecture, repository structure and agent rules.
- `2-plan/`: 14 work packages, dependency DAG, scaling plan and three agent briefs.
- `app/` and `tests/`: FastAPI thin slice and acceptance tests.
- `3-build/EVIDENCE.md`: required scenarios, run commands and verified status.
- `4-review/REVIEW.md`: Appendix C source PR review and ranked findings.
- `5-decisions/DECISIONS.md`: choices and open decisions.
- `SCORECARD.md`: conservative provisional self-score.
- `logs/ORCHESTRATION.md`: truthful disclosure of agent-session evidence.
- `.github/workflows/tests.yml`: CI test workflow.

## Important status and limits
This is a local demo, not production infrastructure. The app uses in-memory state and a local identity stub. Notifications are simulated; durable transactional outbox storage, worker retry/backoff and production authentication remain future work. Acceptance tests have been authored; their execution status is recorded in `3-build/EVIDENCE.md` and must not be described as passing until CI/local output confirms it.

Three concurrent implementation-agent sessions and a separate QA-agent session have not been executed in this environment. No fake timestamps or agent logs are included. See `logs/ROHAN-ACCESS-REQUEST.md` for the access/alternative-evidence request. Confirm an approved route with Rohan before representing Part 3 as fully compliant.

The assignment asks for a private repository link, access confirmation, actual total working time and setup notes to rohan@plentum.com. Enter the real working time and confirm access before sending.
