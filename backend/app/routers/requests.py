"""[A] Firewall port requests: create, list, cancel (user) and approve/reject/revoke (admin)."""
import ipaddress
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from app.database import get_db
from app.errors import ok
from app.models.rule_request import RuleRequest
from app.models.user import User
from app.security.auth import get_current_user, require_admin
from app.security.crypto import decrypt, encrypt
from app.services.audit import log_action
from app.services.risk import get_risk

router = APIRouter(prefix="/requests", tags=["requests"])


class RequestIn(BaseModel):
    host_ip: str
    port: int = Field(ge=1, le=65535)
    protocol: Literal["TCP", "UDP"]
    service_name: str = Field(min_length=1, max_length=100)
    reason: str = Field(min_length=5, max_length=1000)
    source_ip: str
    duration_hours: int = Field(default=24, ge=1, le=720)

    @field_validator("protocol", mode="before")
    @classmethod
    def upper_protocol(cls, v):
        return v.upper() if isinstance(v, str) else v

    @field_validator("host_ip", "source_ip")
    @classmethod
    def valid_ip(cls, v):
        ipaddress.ip_address(v)          # raises ValueError if not an IP
        return v


class DecisionIn(BaseModel):
    action: Literal["approve", "reject", "revoke"]
    reject_reason: Optional[str] = Field(default=None, max_length=500)


def _aware(dt):
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def _ip(request: Request):
    return request.client.host if request.client else None


def req_out(r: RuleRequest) -> dict:
    return {"id": r.id, "user_id": r.user_id, "host_ip": r.host_ip, "port": r.port,
            "protocol": r.protocol, "service_name": r.service_name,
            "reason": decrypt(r.reason_encrypted),                  # decrypted for the API
            "source_ip": r.source_ip, "submitted_from_ip": r.submitted_from_ip,
            "risk_level": r.risk_level, "status": r.status,
            "duration_hours": r.duration_hours,
            "expires_at": r.expires_at.isoformat() if r.expires_at else None,
            "reject_reason": r.reject_reason, "created_at": r.created_at.isoformat()}


def expire_old(db: Session):
    """Expiry without a background job: check whenever requests are read."""
    now = datetime.now(timezone.utc)
    rows = db.query(RuleRequest).filter(RuleRequest.status == "approved").all()
    changed = False
    for r in rows:
        if r.expires_at and _aware(r.expires_at) < now:
            r.status = "expired"
            log_action(db=db, actor_id=None, actor_email="system", action="expire", target_id=r.id, ip_address=None)
            changed = True
    if changed:
        db.commit()


@router.post("", status_code=201)
def create_request(body: RequestIn, request: Request,
                   user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dup = db.query(RuleRequest).filter(
        RuleRequest.host_ip == body.host_ip, RuleRequest.port == body.port,
        RuleRequest.protocol == body.protocol, RuleRequest.source_ip == body.source_ip,
        RuleRequest.status.in_(["pending", "approved"])).first()
    if dup:
        raise HTTPException(status_code=409, detail="Same rule already exists (pending or approved)")
    r = RuleRequest(user_id=user.id, host_ip=body.host_ip, port=body.port,
                    protocol=body.protocol, service_name=body.service_name,
                    reason_encrypted=encrypt(body.reason), source_ip=body.source_ip,
                    submitted_from_ip=_ip(request), risk_level=get_risk(body.port),
                    status="pending", duration_hours=body.duration_hours)
    db.add(r)
    db.flush()                                   # get r.id before the audit line
    log_action(db=db, actor_id=user.id, actor_email=user.email, action="create", target_id=r.id, ip_address=_ip(request))
    db.commit()
    db.refresh(r)
    return ok(req_out(r))


@router.get("")
def list_requests(status: Optional[str] = None, port: Optional[int] = None,
                  protocol: Optional[str] = None,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    expire_old(db)
    q = db.query(RuleRequest)
    if user.role != "admin":                     # a user only ever sees their own
        q = q.filter(RuleRequest.user_id == user.id)
    if status:
        q = q.filter(RuleRequest.status == status)
    if port:
        q = q.filter(RuleRequest.port == port)
    if protocol:
        q = q.filter(RuleRequest.protocol == protocol.upper())
    return ok([req_out(r) for r in q.order_by(RuleRequest.id.desc()).all()])


@router.get("/{request_id}")
def get_request(request_id: int, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    expire_old(db)
    r = db.query(RuleRequest).filter(RuleRequest.id == request_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    if user.role != "admin" and r.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your request")
    return ok(req_out(r))


@router.delete("/{request_id}")
def cancel_request(request_id: int, request: Request,
                   user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.query(RuleRequest).filter(RuleRequest.id == request_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    if r.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not your request")
    if r.status != "pending":
        raise HTTPException(status_code=400, detail="Only a pending request can be cancelled")
    r.status = "cancelled"
    log_action(db=db, actor_id=user.id, actor_email=user.email, action="cancel", target_id=r.id, ip_address=_ip(request))
    db.commit()
    return ok({"id": r.id, "status": r.status})


@router.patch("/{request_id}")
def decide_request(request_id: int, body: DecisionIn, request: Request,
                   admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    r = db.query(RuleRequest).filter(RuleRequest.id == request_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")

    extra = {}
    if body.action == "approve":
        if r.status != "pending":
            raise HTTPException(status_code=400, detail="Only a pending request can be approved")
        r.status = "approved"
        r.decided_by = admin.id
        r.expires_at = datetime.now(timezone.utc) + timedelta(hours=r.duration_hours)
        # Command the admin runs on the server (the app never touches the firewall itself)
        extra["ufw_command"] = (f"sudo ufw allow from {r.source_ip} to any "
                                f"port {r.port} proto {r.protocol.lower()}")
    elif body.action == "reject":
        if r.status != "pending":
            raise HTTPException(status_code=400, detail="Only a pending request can be rejected")
        if not body.reject_reason:
            raise HTTPException(status_code=400, detail="reject_reason is required")
        r.status = "rejected"
        r.decided_by = admin.id
        r.reject_reason = body.reject_reason
    else:  # revoke
        if r.status != "approved":
            raise HTTPException(status_code=400, detail="Only an approved request can be revoked")
        r.status = "revoked"
        r.decided_by = admin.id
        extra["ufw_command"] = (f"sudo ufw delete allow from {r.source_ip} to any "
                                f"port {r.port} proto {r.protocol.lower()}")

    log_action(db=db, actor_id=admin.id, actor_email=admin.email, action=body.action, target_id=r.id, ip_address=_ip(request))
    db.commit()
    db.refresh(r)
    return ok({**req_out(r), **extra})
