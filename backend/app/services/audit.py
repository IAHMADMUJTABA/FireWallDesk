"""[A] Helper used by everyone: db.add only; the caller does db.commit()."""
from app.models.audit import AuditLog


def log_action(db, actor_id, action, request_id=None, client_ip=None):
    db.add(AuditLog(actor_id=actor_id, action=action,
                    request_id=request_id, client_ip=client_ip))
