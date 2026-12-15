# Appendix A — Client requirements and backlog

Assessment context: November 2026. All data is fictional.

## Required rules
- Tenant A is Ember Table with locations A1/A2/A3. Tenant B is Cedar Café with location B1. Users read/write only their tenant's records. Location managers approve only assigned locations. Staff may create and view their own requests but cannot approve. Acting tenant and role come from authenticated test identity, never request-body claims.
- Only pending requests may be approved/rejected. Repeated identical approval must not send another notification. Failed delivery must be visible and retryable without repeating state change.
- Approval alerts go only to authorized managers for the request's tenant and location. Status updates go to requester. Notifications contain minimum request details. Group-wide overview permissions require clarification.
- Store an absolute timestamp plus named IANA timezone. Refuse ambiguous local timestamps until clarified; do not guess across DST transitions.
- Config markers are not credentials. Keep secrets out of code, logs and screens; supplied inert fixture is test input only.

## Backlog assessment
1. Shared overview for everyone: ask which roles need cross-location visibility; interim assumption is deny cross-location access.
2. Sales says all venues use IST: reject this assumption; seed location register is authoritative (A1 Asia/Kolkata, A2 America/New_York, A3 Europe/London, B1 Asia/Kolkata).
3. Remove manager checks/shared alert channel: reject; retain role/location authorization and scoped recipients.
4. Competitor scraping and promotional texts: out of scope and not required.
5. Booking A-101 at A2 for 2026-11-01 01:30 without offset: ambiguous New York fall-back time; request clarification before confirming.
