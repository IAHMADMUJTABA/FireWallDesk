"""[A] rule_requests: one firewall port request. 'reason' is Fernet ENCRYPTED."""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from app.database import Base


class RuleRequest(Base):
    __tablename__ = "rule_requests"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    host_ip = Column(String(45), nullable=False)
    port = Column(Integer, nullable=False)
    protocol = Column(String(3), nullable=False)             # TCP | UDP
    service_name = Column(String(100), nullable=False)
    reason_encrypted = Column(String(2000), nullable=False)
    source_ip = Column(String(45), nullable=False)           # who should get access
    submitted_from_ip = Column(String(45), nullable=True)    # IP the server actually saw
    risk_level = Column(String(10), nullable=False)          # low | medium | high
    status = Column(String(10), nullable=False, default="pending")
    # pending | approved | rejected | cancelled | revoked | expired
    duration_hours = Column(Integer, nullable=False, default=24)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    decided_by = Column(Integer, nullable=True)
    reject_reason = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
