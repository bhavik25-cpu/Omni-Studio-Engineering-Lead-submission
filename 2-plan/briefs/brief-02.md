# Agent brief 02 — Authorization and time

**Mission:** implement tenant, role, location authorization and DST-safe time parsing.

**Own:** policy/time modules and their tests. Do not edit API handlers or notification delivery.

**Contract:** every operation receives a trusted principal; tenant scope is applied before object access; managers may decide only requests at assigned locations; staff cannot decide. Convert accepted local wall time to UTC instant while retaining IANA timezone.

**Acceptance:** cross-tenant read/write denied; missing identity/role denied; same-tenant wrong-location manager denied; New York fall-back fold and spring-forward gap rejected until clarified; tests cover positive and negative paths. Commit on your branch and report actual test output.
