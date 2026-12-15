# Part 3 — Runnable build

## What is implemented

The runnable API is a Python FastAPI application in `app/main.py`. It demonstrates the required staff-to-manager booking-change workflow:

1. Staff creates a request for an assigned location.
2. The API validates tenant, role, location assignment, and local time.
3. The request starts in `pending`.
4. Managers assigned to that exact location receive an approval notification.
5. An authorized manager approves or rejects the request.
6. The requester receives a status notification.
7. A failed notification remains visible and can be retried without repeating the request state transition.

Notification delivery and retry are implemented as an **in-memory local stub**. They are not connected to a real email/SMS provider or durable queue.

## Requirements

- Python 3.10+
- pip

## Install and run

Run these commands from the repository root.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to try the API. The health endpoint is http://127.0.0.1:8000/health.

## Run tests

```bash
PYTHONPATH=. pytest -q
```

PowerShell:

```powershell
$env:PYTHONPATH = "."
pytest -q
```

The 10 acceptance scenarios and verified CI links are documented in [EVIDENCE.md](EVIDENCE.md).

## Local identity

Every protected endpoint uses the demo headers `X-Tenant-Id` and `X-User-Id`. Use IDs from `fixtures/solution-architect/seed.json`. For example:

```http
X-Tenant-Id: A
X-User-Id: staff-a
```

These headers are only for local assessment testing. They must be replaced by verified authentication claims before production use.

## Notification failure and retry demo

The seed fixture includes a manager whose demo notification destination is disabled. Create a request for that manager's location (for example, location `A2`) and inspect `GET /notifications` as that manager. The notification should show `failed`.

Enable the manager's demo destination with `PATCH /notification-destination`:

```json
{
  "enabled": true
}
```

Then call `POST /notifications/{notification_id}/retry`. The notification should become `sent` and its attempt count should increase. Retrying delivery does not approve, reject, or otherwise change the booking request.

## Important implementation limits

- All application state is stored in Python process memory and disappears after restart.
- This is not safe for multiple application workers or production traffic.
- Notification delivery is simulated; there is no external provider.
- Production requires durable storage, a transactional outbox, a background worker, bounded retry/backoff, dead-letter handling, provider idempotency, and real authentication.

See [the architecture](../1-architecture/ARCHITECTURE.md) and [build evidence](EVIDENCE.md) for design details and test coverage.
