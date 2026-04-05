import time

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import build_response
from app.database import get_db
from app.middleware.auth_middleware import get_current_active_user, get_token_from_request, redis_client
from app.middleware.rate_limiter import rate_limit_dependency
from app.schemas.auth import LoginRequest, RefreshRequest
from app.services.auth_service import authenticate_user, create_access_token, create_refresh_token, decode_token
from app.services.pii_service import mask_email

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", dependencies=[Depends(rate_limit_dependency(20, 60))])
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await authenticate_user(payload.email, payload.password, payload.tenant_id, db)
    token_payload = {"user_id": user.id, "tenant_id": user.tenant_id, "email": user.email, "role": user.role.value}
    access_token = create_access_token(token_payload)
    refresh_token = create_refresh_token(token_payload)
    return build_response(
        {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "tenant_id": user.tenant_id,
                "email": mask_email(user.email),
                "role": user.role.value,
                "is_active": user.is_active,
                "last_login": user.last_login,
                "created_at": user.created_at,
            },
        },
        tenant_id=user.tenant_id,
    )


@router.post("/refresh")
async def refresh_token(payload: RefreshRequest):
    decoded = decode_token(payload.refresh_token)
    if decoded.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token is required")
    access_token = create_access_token(
        {
            "user_id": decoded["user_id"],
            "tenant_id": decoded["tenant_id"],
            "email": decoded["email"],
            "role": decoded["role"],
        }
    )
    return build_response({"access_token": access_token, "token_type": "bearer"}, tenant_id=decoded["tenant_id"])


@router.post("/logout")
async def logout(token: str = Depends(get_token_from_request)):
    payload = decode_token(token)
    ttl = max(int(payload["exp"] - time.time()), 1)
    await redis_client.setex(f"blacklist:{token}", ttl, "1")
    return build_response({"logged_out": True}, tenant_id=payload.get("tenant_id"))


@router.get("/me")
async def me(user=Depends(get_current_active_user)):
    return build_response(
        {
            "user": {
                "id": user.id,
                "tenant_id": user.tenant_id,
                "email": mask_email(user.email),
                "role": user.role.value,
                "is_active": user.is_active,
                "last_login": user.last_login,
                "created_at": user.created_at,
            }
        },
        tenant_id=user.tenant_id,
    )
