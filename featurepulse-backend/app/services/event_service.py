from datetime import timedelta
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy import case, distinct, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app import utcnow
from app.models import Event, EventChannel, Feature, FeatureStatus, Tenant
from app.services.pii_service import mask_event


def _compute_feature_status(total_uses: int) -> FeatureStatus:
    if total_uses < 10:
        return FeatureStatus.dead
    if total_uses < 100:
        return FeatureStatus.underused
    return FeatureStatus.active


async def _sync_feature_aggregate(tenant_id: str, feature_name: str, db: AsyncSession) -> None:
    metrics = await db.execute(
        select(func.count(Event.id), func.count(distinct(Event.user_id)), func.max(Event.timestamp)).where(
            Event.tenant_id == tenant_id, Event.feature_name == feature_name
        )
    )
    total_uses, unique_users, last_used_at = metrics.one()
    feature = await db.scalar(select(Feature).where(Feature.tenant_id == tenant_id, Feature.feature_name == feature_name))
    if feature is None:
        feature = Feature(
            id=str(uuid4()),
            tenant_id=tenant_id,
            feature_name=feature_name,
            total_uses=int(total_uses or 0),
            unique_users=int(unique_users or 0),
            last_used_at=last_used_at,
            status=_compute_feature_status(int(total_uses or 0)),
        )
        db.add(feature)
    else:
        feature.total_uses = int(total_uses or 0)
        feature.unique_users = int(unique_users or 0)
        feature.last_used_at = last_used_at
        feature.status = _compute_feature_status(int(total_uses or 0))


async def create_events(tenant_id: str, raw_events: list[dict], db: AsyncSession) -> list[Event]:
    tenant = await db.scalar(select(Tenant).where(Tenant.id == tenant_id))
    if tenant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    if not tenant.tracking_enabled:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tracking is disabled for this tenant")

    events: list[Event] = []
    for raw_event in raw_events:
        payload = mask_event(raw_event)
        try:
            channel = EventChannel(payload["channel"])
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid event channel") from exc
        event = Event(
            id=str(uuid4()),
            tenant_id=tenant_id,
            feature_name=payload["feature_name"],
            user_id=payload["user_id"],
            session_id=payload["session_id"],
            channel=channel,
            event_type=payload["event_type"],
            metadata_json=payload.get("metadata", {}),
            timestamp=payload.get("timestamp") or utcnow(),
        )
        db.add(event)
        events.append(event)

    await db.flush()
    for feature_name in {event.feature_name for event in events}:
        await _sync_feature_aggregate(tenant_id, feature_name, db)

    await db.commit()
    for event in events:
        await db.refresh(event)
    return events


async def get_recent_events(tenant_id: str, page: int, page_size: int, db: AsyncSession) -> tuple[list[dict], int]:
    safe_page = max(page, 1)
    safe_page_size = min(max(page_size, 1), 100)
    total = int(await db.scalar(select(func.count(Event.id)).where(Event.tenant_id == tenant_id)) or 0)
    result = await db.execute(
        select(Event)
        .where(Event.tenant_id == tenant_id)
        .order_by(Event.timestamp.desc())
        .offset((safe_page - 1) * safe_page_size)
        .limit(safe_page_size)
    )
    items = []
    for event in result.scalars().all():
        items.append(
            mask_event(
                {
                    "id": event.id,
                    "tenant_id": event.tenant_id,
                    "feature_name": event.feature_name,
                    "user_id": event.user_id,
                    "session_id": event.session_id,
                    "channel": event.channel.value,
                    "event_type": event.event_type,
                    "metadata": event.metadata_json,
                    "timestamp": event.timestamp,
                }
            )
        )
    return items, total


async def get_feature_session_durations(tenant_id: str, db: AsyncSession) -> dict[str, float]:
    cutoff = utcnow() - timedelta(days=30)
    result = await db.execute(
        select(
            Event.feature_name,
            func.count(distinct(Event.session_id)).label("session_count"),
            func.count(Event.id).label("event_count"),
            func.sum(
                case((Event.channel == EventChannel.mobile, 9), (Event.channel == EventChannel.web, 7), else_=5)
            ).label("weighted_sum"),
        )
        .where(Event.tenant_id == tenant_id, Event.timestamp >= cutoff)
        .group_by(Event.feature_name)
    )
    averages: dict[str, float] = {}
    for feature_name, session_count, event_count, weighted_sum in result.all():
        divisor = max(int(session_count or 0), 1)
        averages[str(feature_name)] = round(float((weighted_sum or event_count or 0) / divisor), 2)
    return averages
