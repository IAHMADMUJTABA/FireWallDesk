from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
def ok(data):
    return {"success": True, "data": data}
def err(code, msg):
    return JSONResponse(status_code=code, content={"success": False, "error": msg})
def register_handlers(app: FastAPI):
    @app.exception_handler(RequestValidationError)
    async def bad_input(request: Request, exc: RequestValidationError):
        msgs = []
        for e in exc.errors():
            field = e["loc"][-1] if e["loc"] else "input"
            msgs.append(f"{field}: {e['msg']}")
        text = "invalid input - " + ", ".join(msgs)
        return err(400, text)
    @app.exception_handler(StarletteHTTPException)
    async def http_err(request: Request, exc: StarletteHTTPException):
        return err(exc.status_code, str(exc.detail))
    @app.exception_handler(Exception)
    async def crash_err(request: Request, exc: Exception):
        return err(500, "internal server error")