"""[A] One consistent JSON format + 422 -> 400 handler."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def ok(data):
    """Success format: {"success": true, "data": ...}"""
    return {"success": True, "data": data}


def _err(status: int, message: str) -> JSONResponse:
    """Error format: {"success": false, "error": "..."}"""
    return JSONResponse(status_code=status, content={"success": False, "error": message})


def register_handlers(app: FastAPI):
    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        parts = []
        for e in exc.errors():
            loc = ".".join(str(x) for x in e["loc"] if x != "body")
            parts.append(f"{loc}: {e['msg']}")
        return _err(400, "Invalid input - " + "; ".join(parts))      # 400, not 422

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(request: Request, exc: StarletteHTTPException):
        return _err(exc.status_code, str(exc.detail))

    @app.exception_handler(Exception)
    async def server_error_handler(request: Request, exc: Exception):
        return _err(500, "Internal server error")
