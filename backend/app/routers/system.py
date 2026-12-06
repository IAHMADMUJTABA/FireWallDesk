from fastapi import APIRouter, Depends, Request
from sqlalchemy import text
from sqlalchemy.orm import Session
from app import config
from app.database import get_db
from app.errors import ok
router = APIRouter()
@router.get("/whoami")
def whoami(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    local_ips = ["127.0.0.1", "::1", "localhost"]
    if config.SERVER_IP:
        local_ips.append(config.SERVER_IP)
    if client_ip in local_ips:
        conn_type = "local"
    else:
        conn_type = "remote"
    return ok({
        "client_ip": client_ip,
        "server_ip": config.SERVER_IP,
        "connection_type": conn_type,
    })
@router.get("/health")
def health(db: Session = Depends(get_db)):
    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "disconnected"
    return ok({
        "status": "ok",
        "database": db_status,
        "server_ip": config.SERVER_IP,
    })