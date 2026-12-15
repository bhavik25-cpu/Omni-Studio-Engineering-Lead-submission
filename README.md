# Omni Studio — Engineering Lead Take-Home

A small, runnable demonstration of a staff booking-change workflow. A staff member creates a request for a location, an authorized manager approves or rejects it, and the system sends a notification to the correct person.

This repository also contains the architecture, delivery plan, agent briefs, Appendix C code review, decision log, and evidence for the Engineering Lead take-home.

> **Project status:** The local FastAPI demo and its 10 acceptance tests are implemented. This is not production-ready infrastructure. The required three concurrent implementation-agent sessions and separate QA-agent session have not been run in this environment. This workflow did not have Claude Code or separate agent sessions/worktrees available, so no parallel execution is claimed. This gap is documented honestly in `logs/ORCHESTRATION.md`.

## Submission owner and time

- **Candidate:** Bhavik Doshi
- **Total working time:** To be entered by the candidate from the actual time spent. Do not guess or invent this value.
- **Assessment scope:** Five-part Engineering Lead take-home.
- **Repository visibility:** Keep this repository private. Give Rohan access to this repository before sending the link.

## Assignment requirements and where to find the evidence

The assignment evaluates engineering judgment and evidence, not code volume. The five required parts and their submission locations are mapped below.

| Assignment part | What the assignment asks for | Evidence in this repository | Status |
|---|---|---|---|
| 1. Architecture | Tenant/location/role permissions; module contracts; request state machine; duplicate-notification prevention and retry; time-zone handling; secrets; failure modes; repo structure and agent rules | `1-architecture/ARCHITECTURE.md`, `REPO-STRUCTURE.md`, `AGENT-RULES.md` | Documents present |
| 2. Plan for up to 100 agents and 3 human engineers | At least 12 work packages with interfaces and acceptance tests; dependency graph and parallel lanes; merge/conflict strategy; agent self-tests, two AI QA layers and human gate; scaling from 3 to 100; human engineer roles; three complete agent briefs | `2-plan/WORKPLAN.md`, `DAG.md`, `SCALING.md`, `briefs/brief-01.md` through `brief-03.md` | Documents present |
| 3. Build a working thin slice | Staff creates request; authorized manager approves/rejects; state changes; correctly scoped notification; required security and failure checks; genuine parallel agent execution and separate QA evidence | `app/`, `tests/`, `fixtures/solution-architect/`, `3-build/EVIDENCE.md`, `logs/ORCHESTRATION.md` | Demo and tests present; required parallel-agent and separate QA execution evidence is missing |
| 4. Review an agent PR | Ranked findings with locations/evidence; merge decision and blockers; actionable fix brief; teaching note to junior engineer | `4-review/REVIEW.md` | Review document present; supplied exercise was reviewed from its provided material and was not independently run as a separate Node checkout |
| 5. Decisions and self-score | Client questions and safe assumptions; rejected options; choices and evidence; AI mistake caught or honestly none; open risks; AI/human contribution estimate; score 1–4 for each criterion with evidence | `5-decisions/DECISIONS.md`, `SCORECARD.md` | Documents present; candidate must verify actual time and contribution estimates |

### Required Part 3 acceptance checks

The assignment asks for commands, expected results, actual results and an executed/not-executed status for each check in `3-build/EVIDENCE.md`.

- Successful create-to-notification flow.
- Cross-tenant read, write and notification denials.
- Staff cannot approve.
- A manager cannot approve a request for another location.
- Missing-role denial.
- Ambiguous local time is rejected until clarified.
- Repeated approval does not send another notification.
- Disabled notification destination is visibly failed or pending, can be retried after enabling it, and retry does not repeat the state change.

The current automated suite documents 10 acceptance scenarios and the two implementation CI runs listed in `3-build/EVIDENCE.md` each reported 10 passing tests. This does **not** prove the separate orchestration requirement below.

### Required orchestration evidence — currently outstanding

The assignment specifically requires at least three implementation agents running at the same time, plus a separate QA agent. Each must use a separate session and its own branch or Git worktree, with overlapping execution times. `logs/ORCHESTRATION.md` must record genuine start/end times that match branches and commits.

Those sessions were **not run** in this environment. No session timestamps, branches, worktrees, agent transcripts or QA results are fabricated. The assignment says to contact Rohan before starting if the available tooling cannot provide this setup, so an approved alternative evidence route is still needed. A README explanation does not replace this required evidence.

### Seven scoring criteria

The evaluators score these criteria independently and then agree on a result:

| Criterion | Weight | Self-score and evidence |
|---|---:|---|
| C1. Architecture and domain design | 20% | See `SCORECARD.md` |
| C2. Splitting work for parallel agents | 20% | See `SCORECARD.md`; actual parallel execution evidence remains outstanding |
| C3. Agent briefs and specs | 15% | See `SCORECARD.md` |
| C4. Codebase structure | 10% | See `SCORECARD.md` |
| C5. Verification and QA | 15% | See `SCORECARD.md`; independent QA-agent evidence remains outstanding |
| C6. Judgment under ambiguity | 10% | See `SCORECARD.md` |
| C7. Review and leadership | 10% | See `SCORECARD.md` |

### Required submission contents

The assignment requests this structure. The repository guide below maps to the files currently present.

```text
README.md
SCORECARD.md
1-architecture/
  ARCHITECTURE.md
  REPO-STRUCTURE.md
  AGENT-RULES.md
2-plan/
  WORKPLAN.md
  DAG.md
  SCALING.md
  briefs/
    brief-01.md
    brief-02.md
    brief-03.md
3-build/
  application source and full Git history (or submission.bundle)
  EVIDENCE.md
4-review/
  REVIEW.md
5-decisions/
  DECISIONS.md
logs/
  ORCHESTRATION.md
  AI-SESSION-EXPORTS.md
```

The assignment also requires the output of `git log --oneline` in `3-build/EVIDENCE.md`. Confirm that the literal output from the actual local repository is included before final handoff; do not replace it with invented history or a guessed command output.

Only export AI sessions from this exercise. Redact secrets and unrelated personal information, and state that redaction was done. Do not submit personal account history. Keep the repository and logs private, and scan the complete submission for secrets before sharing.

### Submission instructions from the assignment

Email `rohan@plentum.com` within 72 hours of receiving the assignment. Include your name, one private repository link that Rohan can open, actual total working time, and any setup/access notes. The assignment says access or alternative evidence arrangements should be agreed with Rohan before starting the timer. The repository link alone does not grant access to a private repository.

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

## 8. First-time walkthrough: use the API from your browser

You do not need Postman for the basic demo. Start the server, then open **http://127.0.0.1:8000/docs**. This is the interactive Swagger page.

### Demo identities

Use these exact values in the request headers. They are fictional local test identities from the seed file, not real accounts or passwords.

| Purpose | `X-Tenant-Id` | `X-User-Id` | Access |
|---|---|---|---|
| Staff member | `A` | `staff-a` | Can create requests for locations A1 and A2 |
| Manager for A1 | `A` | `manager-a1` | Can decide requests for A1 |
| Manager for A2 | `A` | `manager-a2` | Can decide requests for A2; notification destination starts disabled |

### Try the successful request-to-approval flow

1. In Swagger, expand **POST /requests** and click **Try it out**.
2. Enter `A` for `X-Tenant-Id` and `staff-a` for `X-User-Id`.
3. Use this example request body:

```json
{
  "location": "A1",
  "item": "Dinner",
  "requested_for": "Guest 1",
  "local_time": "2026-12-16T19:00:00"
}
```

4. Click **Execute**. A successful response creates a request with status `pending`. Copy the returned request ID.
5. Expand **GET /notifications**. Use tenant `A` and user `manager-a1`, then click **Execute** to see the manager's notification.
6. Expand **POST /requests/{request_id}/decision**. Replace `{request_id}` with the ID from step 4. Use tenant `A`, user `manager-a1`, and an `Idempotency-Key` header such as `approve-demo-001`.
7. Submit this body and click **Execute**:

```json
{
  "decision": "approved"
}
```

8. Check **GET /requests/{request_id}** as the staff user to confirm the status is `approved`. Check **GET /notifications** as `staff-a` to see the status notification.

For a rejection test, create another request and submit `"decision": "rejected"` instead. A request that has already been decided cannot be decided again.

### Try the failed-notification and retry flow

1. Create a request as `A` / `staff-a` for location `A2`.
2. Check **GET /notifications** as `A` / `manager-a2`. The seeded destination is disabled, so the delivery should be visible as failed.
3. As `A` / `manager-a2`, call **PATCH /notification-destination** with:

```json
{
  "enabled": true
}
```

4. Call **POST /notifications/{notification_id}/retry** as the authorized manager, replacing the path value with the failed notification ID.
5. Check **GET /notifications** again. The delivery should now show as sent. Retrying delivery does not change the booking request's decision or create another decision.

### If something does not work

- Confirm the server is still running in the terminal.
- Confirm you are using the exact demo tenant and user IDs above.
- Use a location assigned to the selected user.
- Use a local date/time without a UTC offset. Ambiguous or nonexistent daylight-saving times are intentionally rejected.
- Read the response body and HTTP status in Swagger; authorization failures are expected when testing an unauthorized user.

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

## 9. Important behavior and safety checks

- **Tenant isolation:** request and notification records are scoped by tenant.
- **Role checks:** staff can create requests; managers can make decisions.
- **Location checks:** a manager can decide only requests for assigned locations.
- **Time-zone correctness:** ambiguous daylight-saving times and nonexistent local times are rejected with HTTP 422 instead of guessing.
- **Idempotency:** a repeated decision cannot create a second state transition or duplicate status notification.
- **Notification failure:** a disabled destination creates a visible failed delivery. A manager can enable the destination and retry.
- **No cross-location recipient fallback:** notifications are resolved only for managers assigned to the request's exact location.

## 10. Repository guide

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

## 11. Current limitations — read before deployment

This implementation is an assessment demo, not a production service:

1. **In-memory storage:** requests, idempotency records, and notifications are lost when the process restarts. Multiple server workers would not share consistent state.
2. **Demo identity:** caller-supplied headers are not secure authentication.
3. **Notification stub:** delivery is simulated locally. No real SMS, email, or third-party notification provider is connected.
4. **Production retry design:** a real service needs a durable transactional outbox, a background worker, bounded exponential backoff, dead-letter handling, and provider-level idempotency.
5. **Operations:** production needs audit logging, metrics, tracing, rate limits, secret management, backups, and deployment/security reviews.

The architecture document describes the recommended production design. Do not deploy this demo with real customer data or real credentials.

## 12. Assessment evidence and honest status

- The implementation has 10 documented acceptance tests; see [Build evidence](3-build/EVIDENCE.md).
- [Architecture](1-architecture/ARCHITECTURE.md), [workplan](2-plan/WORKPLAN.md), [DAG](2-plan/DAG.md), [scaling plan](2-plan/SCALING.md), and three agent briefs describe the proposed engineering process.
- [Appendix C review](4-review/REVIEW.md) is a review of the supplied exercise change; it is not a claim that the exercise repository was modified.
- The required three concurrent implementation-agent sessions and separate QA-agent session have not been executed here. The repository does not invent session timestamps, worktrees, agent transcripts, or QA results. See [orchestration disclosure](logs/ORCHESTRATION.md).
- The pull request is intentionally kept as a draft pending resolution of the agent/QA evidence requirement or written approval from Rohan for an alternative route.

## 13. Submission handoff

Before sending the submission:
1. Confirm that Rohan can access this private repository.
2. Resolve the parallel-agent/QA evidence requirement with genuine evidence or written approval for an alternative.
3. Review `SUBMISSION-CHECKLIST.md` and `SCORECARD.md`.
4. Enter the actual time spent; do not estimate or invent it.
5. Send the private repository link and handoff details to `rohan@plentum.com` within the assignment's stated deadline.

No submission email is claimed to have been sent by this repository.
