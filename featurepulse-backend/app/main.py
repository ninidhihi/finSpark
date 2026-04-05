import time

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import API_VERSION, build_response
from app.config import settings
from app.database import init_db
from app.middleware.tenant_middleware import TenantContextMiddleware
from app.routers import analytics_router, auth_router, events_router, features_router, funnels_router, insights_router, settings_router

app = FastAPI(title="FeaturePulse API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(TenantContextMiddleware)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
    print({"path": request.url.path, "method": request.method, "duration_ms": duration_ms, "status": response.status_code})
    return response


@app.on_event("startup")
async def startup_event() -> None:
    await init_db()


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    tenant_id = getattr(request.state, "tenant_id", None)
    return JSONResponse(status_code=exc.status_code, content=build_response({}, tenant_id=tenant_id, success=False, error={"code": exc.status_code, "message": exc.detail}))


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    tenant_id = getattr(request.state, "tenant_id", None)
    return JSONResponse(status_code=500, content=build_response({}, tenant_id=tenant_id, success=False, error={"code": 500, "message": str(exc) if settings.ENVIRONMENT != "production" else "Internal server error"}))


app.include_router(auth_router, prefix="/api")
app.include_router(events_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(features_router, prefix="/api")
app.include_router(funnels_router, prefix="/api")
app.include_router(insights_router, prefix="/api")
app.include_router(settings_router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok", "version": API_VERSION}
