# Omni Studio — Engineering Lead Take-Home

A small, runnable demonstration of a staff booking-change workflow. A staff member creates a request for a location, an authorized manager approves or rejects it, and the system sends a notification to the correct person.

This repository also contains the architecture, delivery plan, agent briefs, Appendix C code review, decision log, and evidence for the Engineering Lead take-home.

> **Project status:** The local FastAPI demo and its 10 acceptance tests are implemented. This is not production-ready infrastructure. The required three concurrent implementation-agent sessions and separate QA-agent session have not been run in this environment. This workflow did not have Claude Code or separate agent sessions/worktrees available, so no parallel execution is claimed. This gap is documented honestly in `logs/ORCHESTRATION.md`.

## 1. What the project does

1. A staff user submits a booking-change request for a location they are assigned to.
2. The API checks the user's tenant, role, location access, and requested local time.
3. The request is saved with status `pending`.
4. Only managers assigned to that same tenant and location receive the approval notification.
5. An authorized manager approves or rejects the request.
6. The request changes to `approved` or `rejected`, and the requester receives a status notification.
7. If a notification destination is disabled, delivery is marked as failed and can be retried. Retrying delivery does not repeat the approval decision.

The demo uses seeded identities and an in-memory store so it can run locally without a cloud account, database server, SMS provider, email provider, or AI API.

## 2. Technology

- **Language:** Python
- **API framework:** FastAPI
- **Validation:** Pydantic
- **Time zones:** Python `zoneinfo` with IANA time-zone names
- **Server:** Uvicorn
- **Tests:** Pytest and FastAPI TestClient
- **Automation:** GitHub Actions

## 3. Requirements

Install:
- Python 3.10 or newer (CI was verified with Python 3.12.16).
- Git.
- A terminal: macOS/Linux Terminal, Windows PowerShell, or VS Code terminal.

## 4. Run the project locally

Open a terminal in the repository root.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

When the server starts, open:
- API health: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs
- OpenAPI schema: http://127.0.0.1:8000/openapi.json

Stop the server with `Ctrl+C`.

## 5. Run automated tests

Activate the virtual environment, then run from the repository root:

```bash
python -m pip install -r requirements.txt
PYTHONPATH=. pytest -q
```

On Windows PowerShell, if `PYTHONPATH` is not already set:

```powershell
$env:PYTHONPATH = "."
pytest -q
```

The documented acceptance suite contains 10 tests. The verified implementation runs are listed in [3-build/EVIDENCE.md](3-build/EVIDENCE.md). A later documentation-only workflow run also completed successfully; do not interpret that as a new 10-test count unless its test job output is inspected.

## 6. Demo users and request headers

The demo loads tenants, users, roles, location assignments, notification settings, and location time zones from:

`fixtures/solution-architect/seed.json`

For local testing, send these headers with API requests:

- `X-Tenant-Id`: tenant identifier.
- `X-User-Id`: user identifier from the seed file.

Example:

```http
X-Tenant-Id: A
X-User-Id: staff-a
```

These headers are only a **local demo identity stub**. They are not authentication. A real deployment must validate a signed session or access token and derive tenant, user, role, and permissions from trusted identity claims.

## 7. Main API endpoints

All endpoints are also available in the interactive Swagger page at `/docs`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check whether the API is running |
| GET | `/locations` | List locations assigned to the current user |
| POST | `/requests` | Create a booking-change request (staff only) |
| GET | `/requests/{request_id}` | Read a request within the current tenant and access scope |
| POST | `/requests/{request_id}/decision` | Approve or reject a pending request (assigned manager only) |
| GET | `/notifications` | List notifications for the current recipient |
| PATCH | `/notification-destination` | Enable or disable the current manager's demo destination |
| POST | `/notifications/{notification_id}/retry` | Retry a failed notification (authorized manager only) |

### Example: create a request

Send `POST /requests` with the staff identity headers and this JSON body:

```json
{
  "location": "A1",
  "item": "Dinner",
  "requested_for": "Guest 1",
  "local_time": "2026-12-16T19:00:00"
}
```

The local time must not contain a UTC offset. The API uses the location's configured IANA time zone and returns the UTC instant in `scheduled_at_utc`.

### Example: approve a request

Send `POST /requests/{request_id}/decision` with an assigned manager's headers:

```http
Idempotency-Key: approve-request-001
Content-Type: application/json
```

```json
{
  "decision": "approved"
}
```

Use `"rejected"` to reject the request. A second decision after the request has already been decided returns HTTP 409 and does not create another status notification.

## 8. Important behavior and safety checks

- **Tenant isolation:** request and notification records are scoped by tenant.
- **Role checks:** staff can create requests; managers can make decisions.
- **Location checks:** a manager can decide only requests for assigned locations.
- **Time-zone correctness:** ambiguous daylight-saving times and nonexistent local times are rejected with HTTP 422 instead of guessing.
- **Idempotency:** a repeated decision cannot create a second state transition or duplicate status notification.
- **Notification failure:** a disabled destination creates a visible failed delivery. A manager can enable the destination and retry.
- **No cross-location recipient fallback:** notifications are resolved only for managers assigned to the request's exact location.

## 9. Repository guide

| Path | What it contains |
|---|---|
| `app/main.py` | FastAPI endpoints and demo business logic |
| `tests/test_api.py` | Automated API and acceptance tests |
| `fixtures/solution-architect/brief.md` | Appendix A requirements fixture |
| `fixtures/solution-architect/seed.json` | Appendix B sample tenants, users, locations, roles, and time zones |
| `1-architecture/ARCHITECTURE.md` | Components, trust boundaries, state machines, and failure handling |
| `1-architecture/REPO-STRUCTURE.md` | Codebase layout and module boundaries |
| `1-architecture/AGENT-RULES.md` | Rules for implementation agents and QA |
| `2-plan/WORKPLAN.md` | 14 work packages with interfaces and acceptance criteria |
| `2-plan/DAG.md` | Work-package dependency graph |
| `2-plan/SCALING.md` | Proposed operating model from 3 to 100 agents |
| `2-plan/briefs/` | Three implementation-agent task briefs |
| `3-build/README.md` | Build and run instructions |
| `3-build/EVIDENCE.md` | Test evidence, scenarios, and known limitations |
| `4-review/REVIEW.md` | Appendix C pull-request review and recommendation |
| `5-decisions/DECISIONS.md` | Assumptions, decisions, trade-offs, and risks |
| `SCORECARD.md` and `5-decisions/SCORECARD.md` | Self-assessment |
| `SUBMISSION-CHECKLIST.md` | Final submission checklist |
| `logs/ORCHESTRATION.md` | Truthful record of agent-session evidence and gaps |
| `logs/ROHAN-ACCESS-REQUEST.md` | Draft request for an approved alternative evidence route |

## 10. Current limitations — read before deployment

This implementation is an assessment demo, not a production service:

1. **In-memory storage:** requests, idempotency records, and notifications are lost when the process restarts. Multiple server workers would not share consistent state.
2. **Demo identity:** caller-supplied headers are not secure authentication.
3. **Notification stub:** delivery is simulated locally. No real SMS, email, or third-party notification provider is connected.
4. **Production retry design:** a real service needs a durable transactional outbox, a background worker, bounded exponential backoff, dead-letter handling, and provider-level idempotency.
5. **Operations:** production needs audit logging, metrics, tracing, rate limits, secret management, backups, and deployment/security reviews.

The architecture document describes the recommended production design. Do not deploy this demo with real customer data or real credentials.

## 11. Assessment evidence and honest status

- The implementation has 10 documented acceptance tests; see [Build evidence](3-build/EVIDENCE.md).
- [Architecture](1-architecture/ARCHITECTURE.md), [workplan](2-plan/WORKPLAN.md), [DAG](2-plan/DAG.md), [scaling plan](2-plan/SCALING.md), and three agent briefs describe the proposed engineering process.
- [Appendix C review](4-review/REVIEW.md) is a review of the supplied exercise change; it is not a claim that the exercise repository was modified.
- The required three concurrent implementation-agent sessions and separate QA-agent session have not been executed here. The repository does not invent session timestamps, worktrees, agent transcripts, or QA results. See [orchestration disclosure](logs/ORCHESTRATION.md).
- The pull request is intentionally kept as a draft pending resolution of the agent/QA evidence requirement or written approval from Rohan for an alternative route.

## 12. Submission handoff

Before sending the submission:
1. Confirm that Rohan can access this private repository.
2. Resolve the parallel-agent/QA evidence requirement with genuine evidence or written approval for an alternative.
3. Review `SUBMISSION-CHECKLIST.md` and `SCORECARD.md`.
4. Enter the actual time spent; do not estimate or invent it.
5. Send the private repository link and handoff details to `rohan@plentum.com` within the assignment's stated deadline.

No submission email is claimed to have been sent by this repository.
