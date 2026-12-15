# Build evidence

## Executed CI verification

**CI status: 10 tests passed.**

GitHub Actions run **#13** completed successfully on the latest branch commit `09753c6c59990abddbd29ac3b17f0f88e793d053`.

- Workflow: [Tests / run #13](https://github.com/bhavik25-cpu/Omni-Studio-Engineering-Lead-submission/actions/runs/49594170041)
- Runtime: Python 3.12.16
- Install: `python -m pip install -r requirements.txt` — passed
- Test command: `pytest -q` — **10 passed, 1 warning in 0.55s**
- Warning: Starlette reports that using `httpx` with `starlette.testclient` is deprecated and recommends `httpx2`. It does not fail this test run.

An earlier CI run failed because the requirements file initially contained literal escaped newline sequences; that was corrected. A subsequent test collection failure was fixed by explicitly setting `PYTHONPATH: .` in CI. The successful run above is the current evidence.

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

```bash
python -m pip install -r requirements.txt
PYTHONPATH=. pytest -q
```

## Known limits and remaining acceptance gaps

- Storage is in-memory and resets on process restart; it is not durable or safe for multi-process production use.
- `X-Tenant-Id` and `X-User-Id` are a local test identity stub, not production authentication.
- Notification delivery is a deterministic local stub. Production needs a transactional outbox committed atomically with the decision, durable queue, bounded retry/backoff, dead-letter handling and provider idempotency.
- The test suite covers the core thin slice, but is not a substitute for independent security/QA review or full production resilience testing.
- Three concurrent implementation-agent sessions and a separate QA-agent session were not executed in this environment. See `logs/ORCHESTRATION.md` and `logs/AI-SESSION-EXPORTS.md`.
- Appendix C source PR review is documented in `4-review/REVIEW.md`; the exercise's reported `npm test` result was not independently reproduced because the supplied diff/description were reviewed rather than executed in a separate Node checkout.
