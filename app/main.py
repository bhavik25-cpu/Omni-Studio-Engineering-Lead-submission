from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field
from typing import Optional
from uuid import uuid4

app = FastAPI(title="Omni Studio Staff Requests API", version="1.0.0")
TENANTS = {
    "ember": {"users": {"staff-e": {"role":"staff","location":"A1"}, "manager-e": {"role":"manager","location":"A1"}}, "menu":["Ember menu item"]},
    "cedar": {"users": {"staff-c": {"role":"staff","location":"A2"}, "manager-c": {"role":"manager","location":"A2"}}, "menu":["Cedar menu item"]},
}
REQUESTS, IDEMPOTENCY, NOTIFICATIONS = {}, {}, []
class RequestIn(BaseModel):
    request_id: Optional[str] = None
    item: str = Field(min_length=1, max_length=200)
    requested_for: str
    timezone: str
    local_time: str
class DecisionIn(BaseModel):
    decision: str = Field(pattern="^(approved|rejected)$")
@app.get("/health")
def health(): return {"status":"ok", "mode":"in-memory-demo"}
def identity(tenant_id, user_id):
    if not tenant_id or not user_id: raise HTTPException(403,"Tenant and user identity are required")
    tenant=TENANTS.get(tenant_id)
    if not tenant or user_id not in tenant["users"]: raise HTTPException(403,"Unknown tenant or user")
    return tenant_id,user_id,tenant["users"][user_id]
def validate_local_time(tz, local):
    try:
        zone=ZoneInfo(tz); naive=datetime.fromisoformat(local)
        if naive.tzinfo is not None: raise ValueError("local_time must not contain an offset")
        a=naive.replace(tzinfo=zone,fold=0); b=naive.replace(tzinfo=zone,fold=1)
        if a.utcoffset()!=b.utcoffset(): raise ValueError("ambiguous local time")
        if a.astimezone(ZoneInfo("UTC")).astimezone(zone).replace(tzinfo=None)!=naive: raise ValueError("nonexistent local time")
        return a.isoformat()
    except (ValueError,ZoneInfoNotFoundError) as e: raise HTTPException(422,f"Invalid or ambiguous timezone value: {e}")
@app.get("/menu")
def menu(x_tenant_id: str|None=Header(None),x_user_id: str|None=Header(None)):
    tid,_,_=identity(x_tenant_id,x_user_id); return {"tenant_id":tid,"items":TENANTS[tid]["menu"]}
@app.post("/requests",status_code=201)
def create_request(body:RequestIn,x_tenant_id:str|None=Header(None),x_user_id:str|None=Header(None)):
    tid,uid,user=identity(x_tenant_id,x_user_id)
    if user["role"]!="staff": raise HTTPException(403,"Only staff may create requests")
    scheduled=validate_local_time(body.timezone,body.local_time); rid=body.request_id or str(uuid4()); key=(tid,rid)
    if key in REQUESTS: return REQUESTS[key]
    record={"id":rid,"tenant_id":tid,"created_by":uid,"location":user["location"],"item":body.item,"requested_for":body.requested_for,"scheduled_at":scheduled,"status":"pending"}
    REQUESTS[key]=record; NOTIFICATIONS.append({"request_id":rid,"tenant_id":tid,"status":"recorded","attempts":1}); return record
@app.post("/requests/{request_id}/decision")
def decide(request_id:str,body:DecisionIn,idempotency_key:str=Header(...,alias="Idempotency-Key"),x_tenant_id:str|None=Header(None),x_user_id:str|None=Header(None)):
    tid,_,user=identity(x_tenant_id,x_user_id)
    if user["role"]!="manager": raise HTTPException(403,"Only managers may decide requests")
    idem=(tid,idempotency_key)
    if idem in IDEMPOTENCY: return IDEMPOTENCY[idem]
    record=REQUESTS.get((tid,request_id))
    if not record: raise HTTPException(404,"Request not found")
    if user["location"]!=record["location"]: raise HTTPException(403,"Manager is not assigned to this location")
    if record["status"]!="pending": raise HTTPException(409,"Request already decided")
    record["status"]=body.decision; result={"request":record,"notification":{"status":"recorded","attempts":1}}
    IDEMPOTENCY[idem]=result; NOTIFICATIONS.append({"request_id":request_id,"tenant_id":tid,"status":"recorded","attempts":1}); return result
@app.get("/notifications")
def notifications(x_tenant_id:str|None=Header(None),x_user_id:str|None=Header(None)):
    tid,_,_=identity(x_tenant_id,x_user_id); return [n for n in NOTIFICATIONS if n["tenant_id"]==tid]
