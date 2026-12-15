# Build evidence

## Executed CI verification

**Verified implementation test result: 10 tests passed.**

The two implementation-focused GitHub Actions runs below both completed successfully on implementation commit `ab6aece2d426b5a81b2ef806989e307da60f3aa3`:

- [Tests / run #23](https://github.com/bhavik25-cpu/Omni-Studio-Engineering-Lead-submission/actions/runs/49594562904) — **10 passed, 1 warning in 0.37s**.
- [Tests / run #22](https://github.com/bhavik25-cpu/Omni-Studio-Engineering-Lead-submission/actions/runs/49594544128) — **10 passed, 1 warning in 0.45s**.
- Runtime: Python 3.12.16.
- Dependency installation and test execution completed successfully.
- Warning: Starlette reports a deprecation notice for using `httpx` with `starlette.testclient` and recommends `httpx2`. It did not fail either run.

A later workflow run, [run #32](https://github.com/bhavik25-cpu/Omni-Studio-Engineering-Lead-submission/actions/runs/49600212629), also completed successfully. Its GitHub Actions job named `pytest` and all listed steps (checkout, Python setup, dependency installation, and `pytest -q`) have a successful conclusion. It ran on documentation commit `00afd113d4740790bbfd9bca6712b0f74f9e0eba`. The available job summary does not expose the test count, so this document does not claim a new numeric test count for run #32.

Earlier CI failures were corrected: the requirements file's literal escaped newline issue was fixed, and test collection was corrected by explicitly setting `PYTHONPATH: .` in CI. Those historical failures are not the current status.

## Acceptance coverage

| Required scenario | Test | Result |
|---|---|---|
| Create request and notify only assigned manager | `test_create_request_and_notify_only_assigned_manager` | Passed |
| Cross-tenant read/write/notification isolation | `test_cross_tenant_read_write_and_notification_isolation` | Passed |
| Staff cannot approve | `test_staff_cannot_approve` | Passed |
| Manager cannot approve another location | `test_manager_cannot_approve_another_location` | Passed |
| Missing identity/invalid role | `test_missing_identity_and_invalid_role_denied` | Passed |
| Ambiguous and nonexistent local time rejected | `test_ambiguous_and_nonexistent_local_times_rejected` | Passed |
| Repeated approval does not duplicate notification | `test_repeated_approval_does_not_duplicate_notification` | Passed |
| Failed delivery visible and retryable | `test_failed_notification_is_visible_and_retryable_without_repeating_state_change` | Passed |
| Failed requester status delivery does not roll back decision | `test_failed_requester_status_notification_does_not_rollback_decision` | Passed |
| Duplicate request ID cannot be replayed by another staff user | `test_duplicate_request_id_cannot_be_replayed_by_another_staff_user` | Passed |

## Local reproduction

Run from the repository root:

```bash
python -m pip install -r requirements.txt
PYTHONPATH=. pytest -q
```

PowerShell:

```powershell
python -m pip install -r requirements.txt
$env:PYTHONPATH = "."
pytest -q
```

## Known limits and remaining acceptance gaps

- Storage is in-memory and resets on process restart; it is not durable or safe for multi-process production use.
- `X-Tenant-Id` and `X-User-Id` are a local test identity stub, not production authentication.
- Notification delivery is a deterministic local stub. The tested failure path remains visible and retryable, and notification failure does not roll back the request decision. Production still needs a transactional outbox committed atomically with the decision, durable queue, bounded retry/backoff, dead-letter handling and provider idempotency.
- The test suite covers the core thin slice, but is not a substitute for independent security/QA review or full production resilience testing.
- Three concurrent implementation-agent sessions and a separate QA-agent session were not executed in this environment. See `logs/ORCHESTRATION.md` and `logs/AI-SESSION-EXPORTS.md`.
- Appendix C source PR review is documented in `4-review/REVIEW.md`; the exercise's reported `npm test` result was not independently reproduced because the supplied diff/description were reviewed rather than executed in a separate Node checkout.

A passing CI run is not proof of the required parallel-agent orchestration or independent QA. Those requirements remain open until genuine evidence is available or Rohan approves an alternative in writing.
