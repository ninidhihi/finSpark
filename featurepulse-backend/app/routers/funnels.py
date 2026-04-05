from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app import build_response
from app.database import get_db
from app.middleware.auth_middleware import get_current_active_user
from app.schemas.funnel import FunnelCreate
from app.services.funnel_service import create_funnel, delete_funnel, get_funnel_results, list_funnels

router = APIRouter(prefix="/funnels", tags=["funnels"])


@router.post("/")
async def create_funnel_route(payload: FunnelCreate, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    funnel = await create_funnel(user.tenant_id, payload.name, payload.steps, user, db)
    return build_response({"funnel": funnel}, tenant_id=user.tenant_id)


@router.get("/")
async def list_funnels_route(user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return build_response({"funnels": await list_funnels(user.tenant_id, db)}, tenant_id=user.tenant_id)


@router.get("/{funnel_id}/results")
async def funnel_results_route(funnel_id: str, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return build_response(await get_funnel_results(user.tenant_id, funnel_id, db), tenant_id=user.tenant_id)


@router.delete("/{funnel_id}")
async def delete_funnel_route(funnel_id: str, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return build_response(await delete_funnel(user.tenant_id, funnel_id, db), tenant_id=user.tenant_id)
