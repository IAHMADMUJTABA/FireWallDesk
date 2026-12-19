"""FROZEN FILE: everything is registered here once. Nobody edits this later.
Run:  uvicorn app.main:app --host 0.0.0.0 --port 8000
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import init_db
from app.errors import register_handlers
from app.routers import auth, admin, system, request as requests


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()          # create tables + first admin
    yield


app = FastAPI(title="FirewallDesk API", version="1.0", lifespan=lifespan)
register_handlers(app)

PREFIX = "/api/v1"
app.include_router(system.router, prefix=PREFIX)     # /health, /whoami
app.include_router(auth.router, prefix=PREFIX)       # /auth/...
app.include_router(requests.router, prefix=PREFIX)   # /requests
app.include_router(admin.router, prefix=PREFIX)      # /admin/...
