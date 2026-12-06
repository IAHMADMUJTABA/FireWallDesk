#
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.errors import ok
from app.models.audit import AuditLog
from app.models.rule_request import RuleRequest
from app.models.user import User
from app.security.auth import require_admin

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
def list_users(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id).all()
    data = []
    for u in users:
        data.append({
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
        })
    return ok(data)


@router.get("/audit-log")
def audit_log(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(200).all()
    data = []
    for row in logs:
        data.append({
            "id": row.id,
            "actor_id": row.actor_id,
            "action": row.action,
            "request_id": row.request_id,
            "client_ip": row.client_ip,
            "created_at": row.created_at.isoformat(),
        })
    return ok(data)


@router.get("/stats")
def stats(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    statuses = ["pending", "approved", "rejected", "cancelled", "revoked", "expired"]
    data = {}
    for s in statuses:
        data[s] = db.query(RuleRequest).filter(RuleRequest.status == s).count()

    data["users"] = db.query(User).count()
    return ok(data)