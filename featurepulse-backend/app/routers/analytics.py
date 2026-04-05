from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app import build_response
from app.database import get_db
from app.middleware.auth_middleware import get_current_active_user
from app.services.analytics_service import get_feature_trend, get_feature_usage, get_funnel, get_kpis, get_tenant_comparison

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _parse_period(period: str) -> int:
    normalized = period.strip().lower()
    if not normalized.endswith("d") or not normalized[:-1].isdigit():
        return 7
    return max(int(normalized[:-1]), 1)


@router.get("/kpis")
async def analytics_kpis(user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return build_response(await get_kpis(user.tenant_id, db), tenant_id=user.tenant_id)


@router.get("/feature-usage")
async def analytics_feature_usage(period: str = Query(default="7d"), user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    days = _parse_period(period)
    features = await get_feature_usage(user.tenant_id, days, db)
    return build_response({"features": features, "period_days": days}, tenant_id=user.tenant_id)


@router.get("/funnel")
async def analytics_funnel(steps: str = Query(...), user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    funnel_steps = [step.strip() for step in steps.split(",") if step.strip()]
    result = await get_funnel(user.tenant_id, funnel_steps, db)
    return build_response(result, tenant_id=user.tenant_id)


@router.get("/tenant-comparison")
async def analytics_tenant_comparison(user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    result = await get_tenant_comparison(user.tenant_id, db)
    return build_response({"tenants": result["tenants"], "features": result["features"]}, tenant_id=user.tenant_id)


@router.get("/feature-trend")
async def analytics_feature_trend(feature_name: str, days: int = Query(default=30, ge=1, le=180), user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    trend = await get_feature_trend(user.tenant_id, feature_name, days, db)
    return build_response({"trend": trend, "feature_name": feature_name}, tenant_id=user.tenant_id)
