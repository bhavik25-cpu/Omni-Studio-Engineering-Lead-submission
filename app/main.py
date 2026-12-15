import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Omni Studio Staff Requests API", version="1.2.0")
ROOT = Path(__file__).resolve().parents[1]
SEED = json.loads((ROOT / "fixtures/solution-architect/seed.json").read_text())

TENANTS = {t["id"]: {"name": t["name"]} for t in SEED["tenants"]}
LOCATIONS = {x["id"]: x for x in SEED["locations"]}
USERS = {u["id"]: u for u in SEED["users"]}
DESTINATIONS = {u["id"]: u.get("notification_enabled", True) for u in SEED["users"]}
REQUESTS, IDEMPOTENCY, NOTIFICATIONS = {}, {}, []


class RequestIn(BaseModel):
    request_id: Optional[str] = None
    location: str
    item: str = Field(min_length=1, max_length=200)
    requested_for: str = Field(min_length=1, max_length=200)
    local_time: str


class DecisionIn(BaseModel):
    decision: str = Field(pattern="^(approved|rejected)$")


class DestinationIn(BaseModel):
    enabled: bool


@app.get("/health")
def health():
    return {"status": "ok", "mode": "in-memory-demo", "seed": "Appendix B"}


def identity(tenant_id, user_id):
    if not tenant_id or not user_id:
        raise HTTPException(403, "Tenant and user identity are required")
    user = USERS.get(user_id)
    if tenant_id not in TENANTS or not user or user["tenant"] != tenant_id:
        raise HTTPException(403, "Unknown tenant or user")
    if user.get("role") not in {"staff", "manager"}:
        raise HTTPException(403, "A valid role is required")
    return tenant_id, user_id, user


def validate_local_time(zone_name, local_value):
    try:
        zone = ZoneInfo(zone_name)
        naive = datetime.fromisoformat(local_value)
        if naive.tzinfo is not None:
            raise ValueError("local_time must be a local wall time without an offset")
        first = naive.replace(tzinfo=zone, fold=0)
        second = naive.replace(tzinfo=zone, fold=1)
        if first.utcoffset() != second.utcoffset():
            raise ValueError("ambiguous local time; clarification is required")
        round_trip = first.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
        if round_trip != naive:
            raise ValueError("nonexistent local time; clarification is required")
        return first.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    except (ValueError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(422, f"Invalid local time: {exc}")


def deliver(notification):
    notification["attempts"] += 1
    recipient = notification["recipient_user_id"]
    if not DESTINATIONS.get(recipient, True):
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
        "details": {"request_id": request_record["id"], "status": request_record["status"]},
    }
    NOTIFICATIONS.append(notification)
    return deliver(notification)


@app.get("/locations")
def locations(x_tenant_id: str | None = Header(None), x_user_id: str | None = Header(None)):
    tenant_id, _, user = identity(x_tenant_id, x_user_id)
    return [
        {"id": loc_id, "timezone": LOCATIONS[loc_id]["zone"]}
        for loc_id in user["locations"]
        if LOCATIONS[loc_id]["tenant"] == tenant_id
    ]


@app.post("/requests", status_code=201)
def create_request(
    body: RequestIn,
    x_tenant_id: str | None = Header(None),
    x_user_id: str | None = Header(None),
):
    tenant_id, user_id, user = identity(x_tenant_id, x_user_id)
    if user["role"] != "staff":
        raise HTTPException(403, "Only staff may create requests")
    location = LOCATIONS.get(body.location)
    if not location or location["tenant"] != tenant_id:
        raise HTTPException(404, "Location not found in this tenant")
    if body.location not in user["locations"]:
        raise HTTPException(403, "Staff is not assigned to this location")

    scheduled_at = validate_local_time(location["zone"], body.local_time)
    request_id = body.request_id or str(uuid4())
    key = (tenant_id, request_id)
    if key in REQUESTS:
        existing = REQUESTS[key]
        if existing["created_by"] != user_id:
            raise HTTPException(409, "Request ID already exists")
        return existing

    record = {
        "id": request_id,
        "tenant_id": tenant_id,
        "created_by": user_id,
        "location": body.location,
        "item": body.item,
        "requested_for": body.requested_for,
        "scheduled_at_utc": scheduled_at,
        "timezone": location["zone"],
        "status": "pending",
    }
    REQUESTS[key] = record

    # Resolve only managers in the same tenant assigned to this exact location.
    for manager_id, manager in USERS.items():
        if manager["tenant"] == tenant_id and manager["role"] == "manager" and body.location in manager["locations"]:
            queue_notification(record, manager_id, "approval_requested")
    return record


@app.get("/requests/{request_id}")
def get_request(
    request_id: str,
    x_tenant_id: str | None = Header(None),
    x_user_id: str | None = Header(None),
):
    tenant_id, user_id, user = identity(x_tenant_id, x_user_id)
    record = REQUESTS.get((tenant_id, request_id))
    if not record:
        raise HTTPException(404, "Request not found")
    if user["role"] == "staff" and record["created_by"] != user_id:
        raise HTTPException(403, "Staff may view only their own requests")
    if user["role"] == "manager" and record["location"] not in user["locations"]:
        raise HTTPException(403, "Manager is not assigned to this location")
    return record


@app.post("/requests/{request_id}/decision")
def decide(
    request_id: str,
    body: DecisionIn,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    x_tenant_id: str | None = Header(None),
    x_user_id: str | None = Header(None),
):
    tenant_id, _, user = identity(x_tenant_id, x_user_id)
    if user["role"] != "manager":
        raise HTTPException(403, "Only managers may decide requests")
    record = REQUESTS.get((tenant_id, request_id))
    if not record:
        raise HTTPException(404, "Request not found")
    if record["location"] not in user["locations"]:
        raise HTTPException(403, "Manager is not assigned to this location")

    idem = (tenant_id, request_id, idempotency_key)
    if idem in IDEMPOTENCY:
        return IDEMPOTENCY[idem]
    if record["status"] != "pending":
        raise HTTPException(409, "Request already decided")

    record["status"] = body.decision
    result = {"request": record}
    IDEMPOTENCY[idem] = result
    # Delivery failure does not roll back the decision; requester delivery is retryable.
    queue_notification(record, record["created_by"], "request_status_updated")
    return result


@app.get("/notifications")
def notifications(x_tenant_id: str | None = Header(None), x_user_id: str | None = Header(None)):
    tenant_id, user_id, _ = identity(x_tenant_id, x_user_id)
    return [
        dict(n) for n in NOTIFICATIONS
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
    if notification["location"] not in user["locations"]:
        raise HTTPException(403, "Manager is not assigned to this notification location")
    if notification["status"] == "sent":
        return notification
    return deliver(notification)
