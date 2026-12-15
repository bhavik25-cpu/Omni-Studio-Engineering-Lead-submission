# Build evidence

## Implemented checks on this branch

The following test cases have been added to `tests/test_api.py`. They are **not marked executed** until a local environment runs the commands and records the actual output.

| Required scenario | Test | Expected result | Execution status |
|---|---|---|---|
| Create request and notify authorized manager | `test_create_request_and_manager_notification` | Request pending; only same-location manager receives alert | Added; execution pending |
| Cross-tenant read/write/notification | `test_cross_tenant_read_and_notification_denied_or_scoped` | Tenant data isolated; forged tenant identity denied | Added; execution pending |
| Staff cannot approve | `test_staff_cannot_approve` | HTTP 403 | Added; execution pending |
| Manager cannot approve another location | `test_manager_cannot_approve_another_location` | HTTP 403 | Added; execution pending |
| Missing role/identity | `test_missing_identity_denied` | HTTP 403 | Added; execution pending |
| Ambiguous local time | `test_ambiguous_local_time_rejected` | HTTP 422 | Added; execution pending |
| Repeated approval | `test_repeated_approval_does_not_duplicate_notification_even_with_new_key` | Second distinct-key attempt is HTTP 409; one status notification | Added; execution pending |
| Disabled destination then retry | `test_disabled_destination_is_visible_and_retryable_without_second_state_change` | Failed delivery visible; enable destination and retry; state remains pending | Added; execution pending |

## Run locally

```bash
python -m pip install -r requirements.txt
pytest -q
```

Copy the actual command output, environment/runtime versions, and date into this file after running. Do not convert “test added” into “test passed” without execution.

## Known implementation limits

- In-memory dictionaries/lists are for a local demonstration only; they are not durable or safe for multi-process production use.
- `X-Tenant-Id` and `X-User-Id` are local test identity headers, not authentication.
- Notification delivery is a deterministic local stub. A production system needs a transactional outbox, durable queue, bounded retries/backoff, dead-letter handling, and provider idempotency.
- The Appendix C review ZIP still requires extraction and review against Appendix A; no source-PR findings are claimed in this build evidence.
