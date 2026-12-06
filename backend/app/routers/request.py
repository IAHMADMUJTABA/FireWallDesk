import ipaddress
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from app.database import get_db
from app.errors import ok
from app.models.rule_request import RuleRequest
from app.models.user import User
from app.security.auth import get_current_user
from app.security.crypto import decrypt, encrypt
from app.services.audit import log_action
from app.services.risk import get_risk
router = APIRouter()
class CreateRuleRequest(BaseModel):
    port: int = Field(..., ge=1, le=65535)
    protocol: str
    source_ip: str = "0.0.0.0/0"
    reason: str = Field(..., min_length=3, max_length=500)
    @field_validator("protocol")
    @classmethod
    def check_protocol(cls, val: str) -> str:
        clean = val.strip().lower()
        if clean not in ("tcp", "udp"):
            raise ValueError("protocol must be tcp or udp")
        return clean
    @field_validator("source_ip")
    @classmethod
    def check_source_ip(cls, val: str) -> str:
        clean = val.strip()
        try:
            ipaddress.ip_network(clean, strict=False)
        except ValueError:
            raise ValueError("invalid source ip")
        return clean
    @field_validator("reason")
    @classmethod
    def check_reason(cls, val: str) -> str:
        clean = val.strip()
        if len(clean) < 3:
            raise ValueError("reason is too short")
        return clean
class ReviewBody(BaseModel):
    note: Optional[str] = Field(default=None, max_length=500)
def format_row(row: RuleRequest) -> dict:
    try:
        plain_reason = decrypt(row.reason_encrypted)
    except Exception:
        plain_reason = ""
    return {
        "id": row.id,
        "user_id": row.user_id,
        "port": row.port,
        "protocol": row.protocol,
        "source_ip": row.source_ip,
        "reason": plain_reason,
        "risk_level": row.risk_level,
        "status": row.status,
        "reviewed_by": row.reviewed_by,
        "review_note": row.review_note,
        "reviewed_at": row.reviewed_at.isoformat() if row.reviewed_at else None,
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


def get_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post("/requests", status_code=201)
def create_request(
    body: CreateRuleRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    dup = (
        db.query(RuleRequest)
        .filter(
            RuleRequest.user_id == current_user.id,
            RuleRequest.port == body.port,
            RuleRequest.protocol == body.protocol,
            RuleRequest.status.in_(["pending", "approved"]),
        )
        .first()
    )
    if dup:
        raise HTTPException(
            status_code=409,
            detail="Active or pending request already exists for this port and protocol",
        )
    risk = get_risk(body.port)
    enc_text = encrypt(body.reason)
    row = RuleRequest(
        user_id=current_user.id,
        port=body.port,
        protocol=body.protocol,
        source_ip=body.source_ip,
        reason_encrypted=enc_text,
        risk_level=risk,
        status="pending",
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    log_action(
        db=db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        action="request_create",
        target_type="rule_request",
        target_id=row.id,
        details=f"port {row.port}/{row.protocol} ({risk} risk)",
        ip_address=get_ip(request),
    )
    return ok(format_row(row))
@router.get("/requests")
def list_requests(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(RuleRequest)
    if current_user.role != "admin":
        q = q.filter(RuleRequest.user_id == current_user.id)
    if status:
        q = q.filter(RuleRequest.status == status.strip().lower())

    rows = q.order_by(RuleRequest.id.desc()).all()
    out = [format_row(r) for r in rows]
    return ok(out)
@router.get("/requests/{req_id}")
def get_request(
    req_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    row = db.query(RuleRequest).filter(RuleRequest.id == req_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Request not found")
    if current_user.role != "admin" and row.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return ok(format_row(row))
@router.patch("/requests/{req_id}/cancel")
def cancel_request(
    req_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    row = db.query(RuleRequest).filter(RuleRequest.id == req_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Request not found")
    if row.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only cancel your own request")
    if row.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending requests can be cancelled")
    row.status = "cancelled"
    db.commit()
    db.refresh(row)
    log_action(
        db=db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        action="request_cancel",
        target_type="rule_request",
        target_id=row.id,
        details=f"port {row.port}/{row.protocol} cancelled",
        ip_address=get_ip(request),
    )
    return ok(format_row(row))
@router.patch("/requests/{req_id}/approve")
def approve_request(
    req_id: int,
    request: Request,
    body: ReviewBody = ReviewBody(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    row = db.query(RuleRequest).filter(RuleRequest.id == req_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Request not found")
    if row.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending requests can be approved")
    row.status = "approved"
    row.reviewed_by = current_user.id
    row.review_note = body.note
    row.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    log_action(
        db=db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        action="request_approve",
        target_type="rule_request",
        target_id=row.id,
        details=body.note or f"approved port {row.port}/{row.protocol}",
        ip_address=get_ip(request),
    )
    return ok(format_row(row))
@router.patch("/requests/{req_id}/reject")
def reject_request(
    req_id: int,
    request: Request,
    body: ReviewBody = ReviewBody(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    row = db.query(RuleRequest).filter(RuleRequest.id == req_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Request not found")
    if row.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending requests can be rejected")
    row.status = "rejected"
    row.reviewed_by = current_user.id
    row.review_note = body.note
    row.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    log_action(
        db=db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        action="request_reject",
        target_type="rule_request",
        target_id=row.id,
        details=body.note or f"rejected port {row.port}/{row.protocol}",
        ip_address=get_ip(request),
    )
    return ok(format_row(row))
@router.patch("/requests/{req_id}/revoke")
def revoke_request(
    req_id: int,
    request: Request,
    body: ReviewBody = ReviewBody(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    row = db.query(RuleRequest).filter(RuleRequest.id == req_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Request not found")
    if row.status != "approved":
        raise HTTPException(status_code=400, detail="Only approved requests can be revoked")
    row.status = "revoked"
    row.reviewed_by = current_user.id
    row.review_note = body.note
    row.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    log_action(
        db=db,
        actor_id=current_user.id,
        actor_email=current_user.email,
        action="request_revoke",
        target_type="rule_request",
        target_id=row.id,
        details=body.note or f"revoked port {row.port}/{row.protocol}",
        ip_address=get_ip(request),
    )
    return ok(format_row(row))