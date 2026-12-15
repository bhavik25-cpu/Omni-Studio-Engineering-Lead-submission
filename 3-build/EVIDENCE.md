# Build evidence

## Commands and actual status

| Check | Command | Expected | Actual | Executed? |
|---|---|---|---|---|
| API test suite | `pytest -q` | All local tests pass | Earlier recorded output: 8 passed; rerun from a fresh clone before submission | Yes, prior local run; not independently reproduced here |
| Successful create + notification | Covered by `test_staff_request_and_notification_event` | Request and event recorded | In-memory event recorded | Yes, local test |
| Cross-tenant read/write/notification | `pytest -q` | Denied / scoped | Current test checks menu and notification scope; cross-tenant write is not directly tested | Partial |
| Staff cannot approve | `pytest -q` | 403 | Covered | Yes |
| Same-tenant wrong-location manager | `pytest -q` | 403 | Not covered by current test suite | No |
| Missing identity/role | `pytest -q` | Denied | Missing identity covered; missing role not separately represented | Partial |
| Ambiguous local time | `pytest -q` | 422 | New York fall-back case covered | Yes |
| Repeated approval | `pytest -q` | One notification side effect | Same idempotency key returns cached result; test covered | Yes |
| Disabled destination then retry | Manual/API test | Failed delivery visible; retry delivers without repeating state change | Not implemented | No |

## Git history
Run `git log --oneline` from the repository root and preserve the output here before final handoff. The repository's actual history is available in GitHub; this document does not invent a history excerpt.

## Limitations
The app is in-memory, demo headers are not authentication, notification retry is absent, and full acceptance coverage is incomplete. Do not represent this as production-ready or fully compliant until the missing checks are implemented and executed.
