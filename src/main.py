import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from __version__ import __version__
from config import get_settings
from core.logger import get_logger
from core.schemas import ApiResponse


settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("startup", extra={"app": settings.app_name, "version": __version__})
    yield
    # Shutdown
    logger.info("shutdown")


app = FastAPI(title=settings.app_name, version=__version__, lifespan=lifespan)

# Routers
# app.include_router(...)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    if request.url.path == "/health":
        return await call_next(request)

    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex
    request.state.request_id = request_id
    start_time = time.perf_counter()
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR  # call_next 에서 예외가 올라오면 500 으로 기록
    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["x-request-id"] = request_id
        return response
    finally:
        logger.info(
            "http_request",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": status_code,
                "duration_ms": round((time.perf_counter() - start_time) * 1000, 2),
                "client_ip": request.client.host if request.client else None,
            },
        )


@app.get("/health")
async def health_check():
    return {"status": "ok", "version": __version__}


@app.exception_handler(Exception)
async def unknown_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", None)
    logger.error(
        "unhandled_exception",
        exc_info=exc,
        extra={"request_id": request_id, "method": request.method, "path": request.url.path},
    )
    # 내부 예외 메시지는 응답에 노출하지 않고, 로그 추적용 request_id 만 돌려준다.
    # 이 응답은 log_requests 미들웨어 바깥(ServerErrorMiddleware)에서 나가므로 x-request-id 를 직접 붙인다.
    base_response = ApiResponse[str](code=1000, message="Unknown Error", data=request_id)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=base_response.model_dump(mode="json"),
        headers={"x-request-id": request_id} if request_id else None,
    )
