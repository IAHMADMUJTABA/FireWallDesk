"""[A] /health and /whoami (same idea as the socket server: LOCAL or REMOTE)."""
import socket
from fastapi import APIRouter, Request
from sqlalchemy import text
from app import config
from app.database import SessionLocal
from app.errors import ok

router = APIRouter(tags=["system"])


@router.get("/whoami")
def whoami(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    is_local = client_ip in ("127.0.0.1", "::1", config.SERVER_IP)
    return ok({"client_ip": client_ip, "server_ip": config.SERVER_IP,
               "type": "local" if is_local else "remote"})


@router.get("/health")
def health():
    try:
        db = SessionLocal()
        try:
            db.execute(text("SELECT 1"))
            db_ok = True
        finally:
            db.close()
    except Exception:
        db_ok = False
    return ok({"hostname": socket.gethostname(), "ip": config.SERVER_IP, "database": db_ok})
