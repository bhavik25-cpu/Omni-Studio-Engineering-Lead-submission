from datetime import datetime
from typing import Optional
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Omni Studio Staff Requests API", version="1.1.0")

# Local-only identity and destination fixtures. These are deliberately not production auth.
TENANTS = {
    "ember": {
        "users": {
            "staff-a1": {"role": "staff", "location": "A1"},
            "staff-a2": {"role": "staff", "location": "A2"},
            "manager-a1": {"role": "manager", "location": "A1"},
            "manager-a2": {"role": "manager", "location": "A2"},
            "manager-a3": {"role": "manager", "location": "A3"},
        },
        "menu": ["Ember menu item"],
    },
    "cedar": {
        "users": {
            "staff-b1": {"role": "staff", "location": "B1"},
            "manager-b1": {"role": "manager", "location": "B1"},
        },
        "menu": ["Cedar menu item"],
    },
}
DESTINATIONS = {
    "staff-a1": True, "staff-a2": True,
    "manager-a1": True, "manager-a2": False, "manager-a3": True,
    "staff-b1": True, "manager-b1": True,
}
REQUESTS, IDEMPOTENCY, NOTIFICATIONS = {}, {}, []


class RequestIn(BaseModel):
    request_id: Optional[str] = None
    item: str = Field(min_length=1, max_length=200)
    requested_for: str = Field(min_length=1, max_length=200)
    timezone: str
    local_time: str


class DecisionIn(BaseModel):
    decision: str = Field(pattern="^(approved|rejected)$")


class DestinationIn(BaseModel):
    enabled: bool


@app.get("/health")
def health():
    return {"status": "ok", "mode": "in-memory-demo"}


def identity(tenant_id, user_id):
    if not tenant_id or not user_id:
        raise HTTPException(403, "Tenant and user identity are required")
    tenant = TENANTS.get(tenant_id)
    if not tenant or user_id not in tenant["users"]:
        raise HTTPException(403, "Unknown tenant or user")
    user = tenant["users"][user_id]
    if user.get("role") not in {"staff", "manager"}:
        raise HTTPException(403, "A valid role is required")
    return tenant_id, user_id, user


def validate_local_time(tz, local):
    try:
        zone = ZoneInfo(tz)
        naive = datetime.fromisoformat(local)
        if naive.tzinfo is not None:
            raise ValueError("local_time must not contain an offset")
        first = naive.replace(tzinfo=zone, fold=0)
        second = naive.replace(tzinfo=zone, fold=1)
        if first.utcoffset() != second.utcoffset():
            raise ValueError("ambiguous local time")
        round_trip = first.astimezone(ZoneInfo("UTC")).astimezone(zone).replace(tzinfo=None)
        if round_trip != naive:
            raise ValueError("nonexistent local time")
        return first.isoformat()
    except (ValueError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(422, f"Invalid or ambiguous timezone value: {exc}")


def deliver(notification):
    notification["attempts"] += 1
    recipient = notification["recipient_user_id"]
    if not DESTINATIONS.get(recipient, False):
        notification["status"] = "failed"
        notification["last_error"] = "destination_disabled"
    else:
        notification["status"] = "sent"
        notification.pop("last_error", None)
    return notification


def queue_notification(request_record, recipient_user_id, event):
    notification = {
        "id": str(uuid4()),
        "request_id": request_record["id"],
        "tenant_id": request_record["tenant_id"],
        "location": request_record["location"],
        "recipient_user_id": recipient_user_id,
        "event": event,
        "status": "pending",
        "attempts": 0,
        "details": {
            "request_id": request_record["id"],
            "status": request_record["status"],
        },
    }
    NOTIFICATIONS.append(notification)
    return deliver(notification)


@app.get("/menu")
def menu(
    x_tenant_id: str | None = Header(None),
    x_user_id: str | None = Header(None),
):
    tenant_id, _, _ = identity(x_tenant_id, x_user_id)
    return {"tenant_id": tenant_id, "items": TENANTS[tenant_id]["menu"]}


@app.post("/requests", status_code=201)
def create_request(
    body: RequestIn,
    x_tenant_id: str | None = Header(None),
    x_user_id: str | None = Header(None),
):
    tenant_id, user_id, user = identity(x_tenant_id, x_user_id)
    if user["role"] != "staff":
        raise HTTPException(403, "Only staff may create requests")

    scheduled_at = validate_local_time(body.timezone, body.local_time)
    request_id = body.request_id or str(uuid4())
    key = (tenant_id, request_id)
    if key in REQUESTS:
        return REQUESTS[key]

    record = {
        "id": request_id,
        "tenant_id": tenant_id,
        "created_by": user_id,
        "location": user["location"],
        "item": body.item,
        "requested_for": body.requested_for,
        "scheduled_at": scheduled_at,
        "timezone": body.timezone,
        "status": "pending",
    }
    REQUESTS[key] = record

    # Alert only managers assigned to this tenant and this exact location.
    managers = TENANTS[tenant_id]["users"]
    for manager_id, manager in managers.items():
        if manager["role"] == "manager" and manager["location"] == record["location"]:
            queue_notification(record, manager_id, "approval_requested")
    return record


@app.post("/requests/{request_id}/decision")
def decide(
    request_id: str,
    body: DecisionIn,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    x_tenant_id: str | None = Header(None),
    x_user_id: str | None = Header(None),
):
    tenant_id, user_id, user = identity(x_tenant_id, x_user_id)
    if user["role"] != "manager":
        raise HTTPException(403, "Only managers may decide requests")

    record = REQUESTS.get((tenant_id, request_id))
    if not record:
        raise HTTPException(404, "Request not found")
    if user["location"] != record["location"]:
        raise HTTPException(403, "Manager is not assigned to this location")

    idem = (tenant_id, request_id, idempotency_key)
    if idem in IDEMPOTENCY:
        return IDEMPOTENCY[idem]
    if record["status"] != "pending":
        raise HTTPException(409, "Request already decided")

    record["status"] = body.decision
    result = {"request": record}
    IDEMPOTENCY[idem] = result
    # State changes once. The requester notification is a separate retryable delivery.
    queue_notification(record, record["created_by"], "request_status_updated")
    return result


@app.get("/notifications")
def notifications(
    x_tenant_id: str | None = Header(None),
    x_user_id: str | None = Header(None),
):
    tenant_id, user_id, _ = identity(x_tenant_id, x_user_id)
    return [
        {**n} for n in NOTIFICATIONS
        if n["tenant_id"] == tenant_id and n["recipient_user_id"] == user_id
    ]


@app.patch("/notification-destination")
def set_own_destination(
    body: DestinationIn,
    x_tenant_id: str | None = Header(None),
    x_user_id: str | None = Header(None),
):
    tenant_id, user_id, user = identity(x_tenant_id, x_user_id)
    if user["role"] != "manager":
        raise HTTPException(403, "Only managers may change their own demo destination")
    DESTINATIONS[user_id] = body.enabled
    return {"tenant_id": tenant_id, "user_id": user_id, "enabled": body.enabled}


@app.post("/notifications/{notification_id}/retry")
def retry_notification(
    notification_id: str,
    x_tenant_id: str | None = Header(None),
    x_user_id: str | None = Header(None),
):
    tenant_id, _, user = identity(x_tenant_id, x_user_id)
    if user["role"] != "manager":
        raise HTTPException(403, "Only managers may retry notifications")
    notification = next(
        (n for n in NOTIFICATIONS if n["id"] == notification_id and n["tenant_id"] == tenant_id),
        None,
    )
    if not notification:
        raise HTTPException(404, "Notification not found")
    if user["location"] != notification["location"]:
        raise HTTPException(403, "Manager is not assigned to this notification location")
    if notification["status"] == "sent":
        return notification
    return deliver(notification)
