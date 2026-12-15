# Build evidence

## Current implementation on this branch

The FastAPI demo now loads the supplied Appendix B fixture from `fixtures/solution-architect/seed.json`. Tenant IDs, user roles, assigned locations, notification-enabled flags, and IANA time zones are sourced from that fixture. The request API does not accept a tenant claim; tenant identity comes from the local test identity headers and is checked against the fixture.

The following acceptance tests have been added to `tests/test_api.py`. **They have not been executed in this environment yet.** Do not interpret test presence as a passing result.

| Required scenario | Test | Expected result | Execution status |
|---|---|---|---|
| Create request and notify authorized manager | `test_create_request_and_notify_only_assigned_manager` | Pending request; same tenant/location manager notified; other tenant receives nothing | Added; execution pending |
| Cross-tenant read/write/notification | `test_cross_tenant_read_write_and_notification_isolation` | Foreign tenant cannot read or create; notifications remain scoped | Added; execution pending |
| Staff cannot approve | `test_staff_cannot_approve` | HTTP 403 | Added; execution pending |
| Manager cannot approve another location | `test_manager_cannot_approve_another_location` | HTTP 403 | Added; execution pending |
| Missing identity/invalid role | `test_missing_identity_and_invalid_role_denied` | HTTP 403 | Added; execution pending |
| Ambiguous and nonexistent local time | `test_ambiguous_and_nonexistent_local_times_rejected` | HTTP 422 pending clarification | Added; execution pending |
| Repeated approval | `test_repeated_approval_does_not_duplicate_notification` | Second distinct-key attempt is HTTP 409; no second status notification | Added; execution pending |
| Disabled destination and retry | `test_failed_notification_is_visible_and_retryable_without_repeating_state_change` | Failed delivery visible; enable destination and retry; business state unchanged | Added; execution pending |
| Failed requester status delivery | `test_failed_requester_status_notification_does_not_rollback_decision` | Decision remains committed; failed status delivery remains visible | Added; execution pending |

## Commands to execute locally

```bash
python -m pip install -r requirements.txt
pytest -q
```

Record the actual runtime versions, command output, and execution date here only after running the commands. No test pass count is claimed in this file.

## Known limits

- Storage is in-memory and resets on process restart; it is not durable or safe for multi-process production use.
- `X-Tenant-Id` and `X-User-Id` are a local test identity stub, not production authentication.
- Notification delivery is a deterministic local stub. Production needs a transactional outbox, durable queue, bounded retry/backoff, dead-letter handling, and provider idempotency.
- No independent three-implementation-agent run or separate QA-agent run has been performed; see `logs/ORCHESTRATION.md`.
- Appendix C review findings are documented in `4-review/REVIEW.md`. The supplied agent diff was reviewed; the exercise repository was not modified or published.
