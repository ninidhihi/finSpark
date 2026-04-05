from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app import build_response
from app.database import get_db
from app.middleware.auth_middleware import get_current_active_user
from app.services.feature_service import get_feature_detail, list_features, toggle_feature_flag

router = APIRouter(prefix="/features", tags=["features"])


@router.get("/")
async def read_features(user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return build_response({"features": await list_features(user.tenant_id, db)}, tenant_id=user.tenant_id)


@router.get("/{feature_name}")
async def read_feature_detail(feature_name: str, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return build_response({"feature": await get_feature_detail(user.tenant_id, feature_name, db)}, tenant_id=user.tenant_id)


@router.patch("/{feature_name}/flag")
async def patch_feature_flag(feature_name: str, request: Request, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    ip_address = request.client.host if request.client else None
    result = await toggle_feature_flag(user.tenant_id, feature_name, user, db, ip_address)
    return build_response(result, tenant_id=user.tenant_id)
