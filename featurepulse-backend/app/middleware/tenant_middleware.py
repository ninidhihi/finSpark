from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.services.auth_service import decode_token


class TenantContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request.state.tenant_id = None
        authorization = request.headers.get("Authorization", "")
        if authorization.startswith("Bearer "):
            token = authorization.removeprefix("Bearer ").strip()
            try:
                payload = decode_token(token)
                request.state.tenant_id = payload.get("tenant_id")
            except Exception:
                request.state.tenant_id = None
        response = await call_next(request)
        return response
