"""[A] audit_log: rows are only ever ADDED (who, what, when, from which IP)."""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base


class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(Integer, primary_key=True)
    actor_id = Column(Integer, nullable=True)       # None = system (e.g. expiry)
    action = Column(String(30), nullable=False)     # login, create, approve, reject, cancel, revoke, expire ...
    request_id = Column(Integer, nullable=True)
    client_ip = Column(String(45), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
