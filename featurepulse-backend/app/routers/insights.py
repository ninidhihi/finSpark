from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app import build_response
from app.database import get_db
from app.middleware.auth_middleware import get_current_active_user
from app.services.insight_service import generate_insights

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/")
async def read_insights(user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return build_response({"insights": await generate_insights(user.tenant_id, db)}, tenant_id=user.tenant_id)


@router.post("/refresh")
async def refresh_insights(user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return build_response({"insights": await generate_insights(user.tenant_id, db)}, tenant_id=user.tenant_id)
