"""[B] Database connection (SQLAlchemy ORM, PostgreSQL via DATABASE_URL)."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app import config

engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    
    import app.models  
    from app.models.user import User
    from app.security.auth import hash_password
    from app.security.crypto import encrypt

    Base.metadata.create_all(bind=engine)
    if config.ADMIN_EMAIL and config.ADMIN_PASSWORD:
        db = SessionLocal()
        try:
            if not db.query(User).filter(User.email == config.ADMIN_EMAIL).first():
                db.add(User(name="Admin", email=config.ADMIN_EMAIL,
                            password_hash=hash_password(config.ADMIN_PASSWORD),
                            phone_encrypted=encrypt("0000000000"), role="admin"))
                db.commit()
        finally:
            db.close()
