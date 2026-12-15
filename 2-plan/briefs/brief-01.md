# Agent brief 01 — Request lifecycle

**Mission:** implement the staff request lifecycle API only.

**Own:** request domain/service and request endpoints. Do not edit identity, notification, migrations or shared policy modules.

**Contract:** accept an authenticated principal from the identity adapter; never trust tenant or role from request JSON. Create a pending request for the principal's assigned location. Return stable request ID, tenant, location, status and normalized timestamp.

**Acceptance:** staff can create and list only own-tenant requests; non-staff cannot create; invalid transitions are rejected; add unit tests. Use IANA zones and reject ambiguous/nonexistent local times without explicit resolution. Run tests and report exact commands/results. Commit on your branch; do not claim tests you did not run.
