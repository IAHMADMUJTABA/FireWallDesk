from app.models.audit import AuditLog
def log_action(
    db,
    actor_id,
    actor_email,
    action,
    target_type=None,
    target_id=None,
    details=None,
    ip_address=None,
):
    entry = AuditLog(
        actor_id=actor_id,
        actor_email=actor_email,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details,
        ip_address=ip_address,
    )
    db.add(entry)
    db.commit()