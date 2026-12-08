# SQLAlchemy User ORM model and role definitions
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    phone_encrypted = Column(String(500), nullable=False)
    role = Column(String(10), nullable=False, default="user")  
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
