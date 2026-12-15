# Omni Studio — Engineering Lead Take-Home

Runnable Python/FastAPI demonstration of a tenant-scoped staff request and manager decision workflow.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs and GET /health.

## Test

```bash
pytest -q
```

Demo headers: X-Tenant-Id: ember and X-User-Id: staff-e (or manager-e). Cedar users: staff-c and manager-c.

## Limitations
This is an in-memory local demo, not production-ready. State is lost on restart; identity is represented by trusted demo headers; notification events are recorded but no provider delivery or retry/outbox is implemented. Production requires verified authentication, PostgreSQL transactions, durable outbox/workers, bounded retries, audit retention, rate limiting, and independent security/QA review.

No separate implementation AI-agent sessions or independent QA session are claimed. See ORCHESTRATION.md.
