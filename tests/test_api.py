from fastapi.testclient import TestClient

from app.main import app, DESTINATIONS, REQUESTS, IDEMPOTENCY, NOTIFICATIONS

client = TestClient(app)


def setup_function():
    REQUESTS.clear()
    IDEMPOTENCY.clear()
    NOTIFICATIONS.clear()
    DESTINATIONS.update({
        "staff-a1": True, "staff-a2": True,
        "manager-a1": True, "manager-a2": False, "manager-a3": True,
        "staff-b1": True, "manager-b1": True,
    })


def h(user, tenant="ember"):
    return {"X-Tenant-Id": tenant, "X-User-Id": user}


def payload(**overrides):
    data = {
        "item": "Dinner",
        "requested_for": "Guest 1",
        "timezone": "Asia/Kolkata",
        "local_time": "2026-12-16T19:00:00",
    }
    data.update(overrides)
    return data


def create_a1():
    response = client.post("/requests", headers=h("staff-a1"), json=payload())
    assert response.status_code == 201
    return response.json()


def test_create_request_and_manager_notification():
    request = create_a1()
    messages = client.get("/notifications", headers=h("manager-a1")).json()
    assert request["status"] == "pending"
    assert len(messages) == 1
    assert messages[0]["event"] == "approval_requested"
    assert messages[0]["status"] == "sent"


def test_cross_tenant_read_and_notification_denied_or_scoped():
    create_a1()
    assert client.get("/menu", headers=h("staff-b1", "cedar")).json()["tenant_id"] == "cedar"
    assert client.get("/notifications", headers=h("manager-b1", "cedar")).json() == []
    assert client.post("/requests", headers=h("staff-a1", "cedar"), json=payload()).status_code == 403


def test_staff_cannot_approve():
    request = create_a1()
    response = client.post(
        f"/requests/{request['id']}/decision",
        headers={**h("staff-a1"), "Idempotency-Key": "staff-approve"},
        json={"decision": "approved"},
    )
    assert response.status_code == 403


def test_manager_cannot_approve_another_location():
    request = create_a1()
    response = client.post(
        f"/requests/{request['id']}/decision",
        headers={**h("manager-a2"), "Idempotency-Key": "wrong-location"},
        json={"decision": "approved"},
    )
    assert response.status_code == 403


def test_missing_identity_denied():
    assert client.get("/menu").status_code == 403


def test_ambiguous_local_time_rejected():
    response = client.post(
        "/requests",
        headers=h("staff-a2"),
        json=payload(timezone="America/New_York", local_time="2026-11-01T01:30:00"),
    )
    assert response.status_code == 422


def test_repeated_approval_does_not_duplicate_notification_even_with_new_key():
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
    assert first.status_code == 200
    assert second.status_code == 409
    requester_messages = [
        n for n in NOTIFICATIONS
        if n["event"] == "request_status_updated" and n["request_id"] == request["id"]
    ]
    assert len(requester_messages) == 1


def test_disabled_destination_is_visible_and_retryable_without_second_state_change():
    response = client.post(
        "/requests",
        headers=h("staff-a2"),
        json=payload(timezone="America/New_York", local_time="2026-11-02T19:00:00"),
    )
    assert response.status_code == 201
    failed = client.get("/notifications", headers=h("manager-a2")).json()
    assert len(failed) == 1 and failed[0]["status"] == "failed"
    notification_id = failed[0]["id"]

    assert client.patch(
        "/notification-destination",
        headers=h("manager-a2"),
        json={"enabled": True},
    ).status_code == 200
    retried = client.post(
        f"/notifications/{notification_id}/retry",
        headers=h("manager-a2"),
    )
    assert retried.status_code == 200
    assert retried.json()["status"] == "sent"
    assert retried.json()["attempts"] == 2
    assert REQUESTS[("ember", response.json()["id"])]["status"] == "pending"


def test_notification_visibility_is_tenant_and_recipient_scoped():
    create_a1()
    assert len(client.get("/notifications", headers=h("manager-a1")).json()) == 1
    assert client.get("/notifications", headers=h("manager-b1", "cedar")).json() == []
