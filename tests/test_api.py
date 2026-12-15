from fastapi.testclient import TestClient

from app.main import app, DESTINATIONS, REQUESTS, IDEMPOTENCY, NOTIFICATIONS

client = TestClient(app)


def setup_function():
    REQUESTS.clear()
    IDEMPOTENCY.clear()
    NOTIFICATIONS.clear()
    DESTINATIONS.update({
        "staff-a": True, "manager-a1": True, "manager-a2": False,
        "manager-a3": True, "manager-b": True,
    })


def h(user, tenant="A"):
    return {"X-Tenant-Id": tenant, "X-User-Id": user}


def payload(**overrides):
    data = {
        "location": "A1",
        "item": "Dinner",
        "requested_for": "Guest 1",
        "local_time": "2026-12-16T19:00:00",
    }
    data.update(overrides)
    return data


def create_a1():
    response = client.post("/requests", headers=h("staff-a"), json=payload())
    assert response.status_code == 201
    return response.json()


def test_create_request_and_notify_only_assigned_manager():
    request = create_a1()
    messages = client.get("/notifications", headers=h("manager-a1")).json()
    assert request["status"] == "pending"
    assert request["timezone"] == "Asia/Kolkata"
    assert request["scheduled_at_utc"].endswith("Z")
    assert len(messages) == 1 and messages[0]["status"] == "sent"
    assert client.get("/notifications", headers=h("manager-b", "B")).json() == []


def test_cross_tenant_read_write_and_notification_isolation():
    request = create_a1()
    assert client.get(f"/requests/{request['id']}", headers=h("manager-b", "B")).status_code == 404
    assert client.post("/requests", headers=h("staff-a", "B"), json=payload()).status_code == 403
    assert client.get("/notifications", headers=h("manager-b", "B")).json() == []


def test_staff_cannot_approve():
    request = create_a1()
    response = client.post(
        f"/requests/{request['id']}/decision",
        headers={**h("staff-a"), "Idempotency-Key": "staff-approve"},
        json={"decision": "approved"},
    )
    assert response.status_code == 403


def test_manager_cannot_approve_another_location():
    request = client.post(
        "/requests",
        headers=h("staff-a"),
        json=payload(location="A2", local_time="2026-11-02T19:00:00"),
    )
    assert request.status_code == 201
    response = client.post(
        f"/requests/{request.json()['id']}/decision",
        headers={**h("manager-a1"), "Idempotency-Key": "wrong-location"},
        json={"decision": "approved"},
    )
    assert response.status_code == 403


def test_missing_identity_and_invalid_role_denied():
    assert client.get("/locations").status_code == 403
    from app.main import USERS
    USERS["bad-role"] = {"id": "bad-role", "tenant": "A", "role": "viewer", "locations": ["A1"]}
    assert client.get("/locations", headers=h("bad-role")).status_code == 403
    USERS.pop("bad-role")


def test_ambiguous_and_nonexistent_local_times_rejected():
    ambiguous = client.post(
        "/requests", headers=h("staff-a"),
        json=payload(location="A2", local_time="2026-11-01T01:30:00"),
    )
    assert ambiguous.status_code == 422
    nonexistent = client.post(
        "/requests", headers=h("staff-a"),
        json=payload(location="A2", local_time="2026-03-08T02:30:00"),
    )
    assert nonexistent.status_code == 422


def test_repeated_approval_does_not_duplicate_notification():
    request = create_a1()
    first = client.post(
        f"/requests/{request['id']}/decision",
        headers={**h("manager-a1"), "Idempotency-Key": "approve-1"},
        json={"decision": "approved"},
    )
    second = client.post(
        f"/requests/{request['id']}/decision",
        headers={**h("manager-a1"), "Idempotency-Key": "approve-2"},
        json={"decision": "approved"},
    )
    assert first.status_code == 200 and second.status_code == 409
    requester_messages = [
        n for n in NOTIFICATIONS
        if n["event"] == "request_status_updated" and n["request_id"] == request["id"]
    ]
    assert len(requester_messages) == 1


def test_failed_notification_is_visible_and_retryable_without_repeating_state_change():
    response = client.post(
        "/requests", headers=h("staff-a"),
        json=payload(location="A2", local_time="2026-11-02T19:00:00"),
    )
    assert response.status_code == 201
    failed = client.get("/notifications", headers=h("manager-a2")).json()
    assert len(failed) == 1 and failed[0]["status"] == "failed"
    notification_id = failed[0]["id"]

    assert client.patch(
        "/notification-destination", headers=h("manager-a2"), json={"enabled": True}
    ).status_code == 200
    retried = client.post(
        f"/notifications/{notification_id}/retry", headers=h("manager-a2")
    )
    assert retried.status_code == 200
    assert retried.json()["status"] == "sent" and retried.json()["attempts"] == 2
    assert REQUESTS[("A", response.json()["id"])]["status"] == "pending"


def test_failed_requester_status_notification_does_not_rollback_decision():
    request = create_a1()
    from app.main import DESTINATIONS
    DESTINATIONS["staff-a"] = False
    decided = client.post(
        f"/requests/{request['id']}/decision",
        headers={**h("manager-a1"), "Idempotency-Key": "approve-failed-delivery"},
        json={"decision": "approved"},
    )
    assert decided.status_code == 200
    assert decided.json()["request"]["status"] == "approved"
    failed = client.get("/notifications", headers=h("staff-a")).json()
    status_updates = [n for n in failed if n["event"] == "request_status_updated"]
    assert len(status_updates) == 1 and status_updates[0]["status"] == "failed"

def test_duplicate_request_id_cannot_be_replayed_by_another_staff_user():
    first = client.post(
        "/requests", headers=h("staff-a"),
        json=payload(request_id="stable-request-123"),
    )
    assert first.status_code == 201
    # The seed staff user is assigned to A1 and A2; the same tenant/location
    # identity may safely retry its own create request.
    own_retry = client.post(
        "/requests", headers=h("staff-a"),
        json=payload(request_id="stable-request-123"),
    )
    assert own_retry.status_code == 201
    assert own_retry.json()["created_by"] == "staff-a"
    from app.main import USERS
    USERS["other-staff-a"] = {
        "id": "other-staff-a", "tenant": "A", "role": "staff", "locations": ["A1"]
    }
    try:
        replay = client.post(
            "/requests", headers=h("other-staff-a"),
            json=payload(request_id="stable-request-123"),
        )
        assert replay.status_code == 409
    finally:
        USERS.pop("other-staff-a")
