# Part 3 — Runnable build

The runnable FastAPI demo is in the repository root under `app/`, with tests in `tests/`. This preserves the Git history of the build repository. Run from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest -q
```

Current implementation is an in-memory local demo. Notification retry/outbox is not implemented in the current app; see EVIDENCE.md. No real authentication or external delivery is used.
