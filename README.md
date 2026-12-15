# Omni Studio — Engineering Lead Take-Home

**Candidate:** Bhavik Doshi  
**Repository:** private GitHub repository  
**Assessment context:** November 2026  
**Working time:** Not reliably tracked; enter the actual total before emailing Rohan.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Run tests with `pytest -q`. OpenAPI docs: http://127.0.0.1:8000/docs

## Demo identities
Use `X-Tenant-Id` and `X-User-Id` headers as local-only identity stubs. These headers are not authentication and must never be used as a production trust boundary. Available identities are defined in `app/main.py`.

## Submission map
- `1-architecture/`: architecture, repo structure and agent rules.
- `2-plan/`: 14 work packages, DAG, scaling and three agent briefs.
- `3-build/`: runnable app location, evidence and limitations.
- `4-review/`: review notes; original Appendix C source diff was not present in the accessible workspace, so this is not claimed as a verified review of that PR.
- `5-decisions/`: decisions and open risks.
- `logs/`: truthful orchestration disclosure.
- `fixtures/solution-architect/`: Appendix A and B source fixtures.

## Important status
This is a local demo, not production work. The current API uses in-memory state and demo identity headers. Durable notification retry is not implemented. Three concurrent implementation-agent sessions and a separate QA-agent session were not executed; no fake logs or timestamps are included. The required Appendix C review bundle/diff was not accessible in the workspace. Therefore this repository is **not yet a fully compliant final submission**. Do not claim otherwise in the handoff.

The assignment requests one private repository and an email to rohan@plentum.com with the link, total working time and setup notes. Confirm Rohan has repository access before sending.
