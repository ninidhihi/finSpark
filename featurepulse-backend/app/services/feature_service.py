from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditLog, Event, Feature, FeatureStatus, User
from app.services.analytics_service import get_feature_trend
from app.services.event_service import get_feature_session_durations


def _derive_status(total_uses: int) -> FeatureStatus:
    if total_uses < 10:
        return FeatureStatus.dead
    if total_uses < 100:
        return FeatureStatus.underused
    return FeatureStatus.active


async def list_features(tenant_id: str, db: AsyncSession) -> list[dict]:
    result = await db.execute(select(Feature).where(Feature.tenant_id == tenant_id).order_by(Feature.total_uses.desc()))
    session_averages = await get_feature_session_durations(tenant_id, db)
    items = []
    for feature in result.scalars().all():
        feature.status = _derive_status(feature.total_uses)
        items.append(
            {
                "feature_name": feature.feature_name,
                "total_uses": feature.total_uses,
                "unique_users": feature.unique_users,
                "avg_session_time": session_averages.get(feature.feature_name, 0.0),
                "last_used_at": feature.last_used_at,
                "status": feature.status.value,
                "flagged_for_removal": feature.flagged_for_removal,
            }
        )
    await db.commit()
    return items


async def get_feature_detail(tenant_id: str, feature_name: str, db: AsyncSession) -> dict:
    feature = await db.scalar(select(Feature).where(Feature.tenant_id == tenant_id, Feature.feature_name == feature_name))
    if feature is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feature not found")

    session_averages = await get_feature_session_durations(tenant_id, db)
    trend = await get_feature_trend(tenant_id, feature_name, 30, db)
    segments_result = await db.execute(
        select(Event.channel, func.count(Event.id))
        .where(Event.tenant_id == tenant_id, Event.feature_name == feature_name)
        .group_by(Event.channel)
        .order_by(func.count(Event.id).desc())
    )
    top_segments = [row[0].value for row in segments_result.all()] or ["web", "mobile"]
    status = _derive_status(feature.total_uses)
    return {
        "feature_name": feature.feature_name,
        "total_uses": feature.total_uses,
        "unique_users": feature.unique_users,
        "avg_session_time": session_averages.get(feature.feature_name, 0.0),
        "last_used_at": feature.last_used_at,
        "status": status.value,
        "flagged_for_removal": feature.flagged_for_removal,
        "trend": trend,
        "top_user_segments": top_segments,
        "ai_insight": {
            "title": f"{feature_name} health update",
            "description": f"{feature_name} is currently {status.value} with {feature.total_uses} tracked uses for this tenant.",
        },
    }


async def toggle_feature_flag(tenant_id: str, feature_name: str, actor: User, db: AsyncSession, ip_address: str | None = None) -> dict:
    feature = await db.scalar(select(Feature).where(Feature.tenant_id == tenant_id, Feature.feature_name == feature_name))
    if feature is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feature not found")
    previous = feature.flagged_for_removal
    feature.flagged_for_removal = not feature.flagged_for_removal
    db.add(
        AuditLog(
            id=str(uuid4()),
            tenant_id=tenant_id,
            user_id=actor.id,
            action="toggle_flagged_for_removal",
            entity_type="feature",
            entity_id=feature.feature_name,
            old_value={"flagged_for_removal": previous},
            new_value={"flagged_for_removal": feature.flagged_for_removal},
            ip_address=ip_address,
        )
    )
    await db.commit()
    return {"feature_name": feature.feature_name, "flagged_for_removal": feature.flagged_for_removal}
