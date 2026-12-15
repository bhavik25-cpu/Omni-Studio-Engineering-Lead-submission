from fastapi.testclient import TestClient
from app.main import app, REQUESTS, IDEMPOTENCY, NOTIFICATIONS
client=TestClient(app)
def setup_function(): REQUESTS.clear(); IDEMPOTENCY.clear(); NOTIFICATIONS.clear()
def h(user,tenant="ember"): return {"X-Tenant-Id":tenant,"X-User-Id":user}
def payload(**kw):
 d={"item":"Dinner","requested_for":"Guest 1","timezone":"Asia/Kolkata","local_time":"2026-12-16T19:00:00"}; d.update(kw); return d
def test_staff_request_and_notification_event():
 r=client.post('/requests',headers=h('staff-e'),json=payload()); assert r.status_code==201 and len(NOTIFICATIONS)==1
def test_tenant_isolation():
 client.post('/requests',headers=h('staff-e'),json=payload()); assert client.get('/menu',headers=h('staff-c','cedar')).json()['items']==['Cedar menu item']; assert client.get('/notifications',headers=h('staff-c','cedar')).json()==[]
def test_staff_cannot_approve():
 x=client.post('/requests',headers=h('staff-e'),json=payload()).json(); r=client.post(f"/requests/{x['id']}/decision",headers={**h('staff-e'),'Idempotency-Key':'k'},json={'decision':'approved'}); assert r.status_code==403
def test_other_tenant_manager_cannot_approve():
 x=client.post('/requests',headers=h('staff-e'),json=payload()).json(); r=client.post(f"/requests/{x['id']}/decision",headers={**h('manager-c','cedar'),'Idempotency-Key':'k'},json={'decision':'approved'}); assert r.status_code==404
def test_missing_identity_rejected(): assert client.get('/menu').status_code==403
def test_ambiguous_new_york_time_rejected():
 r=client.post('/requests',headers=h('staff-e'),json=payload(timezone='America/New_York',local_time='2026-11-01T01:30:00')); assert r.status_code==422
def test_duplicate_approval_idempotent():
 x=client.post('/requests',headers=h('staff-e'),json=payload()).json(); headers={**h('manager-e'),'Idempotency-Key':'approve-1'}; a=client.post(f"/requests/{x['id']}/decision",headers=headers,json={'decision':'approved'}); b=client.post(f"/requests/{x['id']}/decision",headers=headers,json={'decision':'approved'}); assert a.status_code==200 and b.status_code==200 and len(NOTIFICATIONS)==2
def test_notification_list_tenant_scoped():
 client.post('/requests',headers=h('staff-e'),json=payload()); assert len(client.get('/notifications',headers=h('staff-e')).json())==1; assert client.get('/notifications',headers=h('staff-c','cedar')).json()==[]
