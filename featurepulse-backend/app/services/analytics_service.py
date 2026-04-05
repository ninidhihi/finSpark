from collections import defaultdict
from datetime import timedelta

from sqlalchemy import distinct, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app import utcnow
from app.models import Event, Feature, FeatureStatus, Tenant


def _normalize_step(value: str) -> str:
    return value.strip().lower().replace(" ", "_")


async def get_kpis(tenant_id: str, db: AsyncSession) -> dict:
    start_of_day = utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    total_events_today = int(await db.scalar(select(func.count(Event.id)).where(Event.tenant_id == tenant_id, Event.timestamp >= start_of_day)) or 0)
    active_features = int(await db.scalar(select(func.count(Feature.id)).where(Feature.tenant_id == tenant_id, Feature.status == FeatureStatus.active)) or 0)
    unused_features = int(await db.scalar(select(func.count(Feature.id)).where(Feature.tenant_id == tenant_id, Feature.total_uses < 10)) or 0)
    funnel = await get_funnel(tenant_id, ["login", "dashboard", "loan_apply", "submit", "approval"], db)
    dropoffs = [step["dropoff_pct"] for step in funnel["funnel"][:-1]]
    return {
        "total_events_today": total_events_today,
        "active_features": active_features,
        "unused_features": unused_features,
        "dropoff_rate": round(sum(dropoffs) / len(dropoffs), 2) if dropoffs else 0.0,
    }


async def get_feature_usage(tenant_id: str, period_days: int, db: AsyncSession) -> list:
    current_start = utcnow() - timedelta(days=period_days)
    previous_start = current_start - timedelta(days=period_days)
    current_result = await db.execute(
        select(Event.feature_name, func.count(Event.id), func.count(distinct(Event.user_id)))
        .where(Event.tenant_id == tenant_id, Event.timestamp >= current_start)
        .group_by(Event.feature_name)
    )
    previous_result = await db.execute(
        select(Event.feature_name, func.count(Event.id))
        .where(Event.tenant_id == tenant_id, Event.timestamp >= previous_start, Event.timestamp < current_start)
        .group_by(Event.feature_name)
    )
    current_map = {row[0]: (int(row[1]), int(row[2])) for row in current_result.all()}
    previous_map = {row[0]: int(row[1]) for row in previous_result.all()}
    items = []
    for feature_name, (count, unique_users) in current_map.items():
        previous_count = previous_map.get(feature_name, 0)
        trend_pct = 100.0 if previous_count == 0 and count > 0 else round(((count - previous_count) / previous_count) * 100, 2) if previous_count else 0.0
        items.append({"feature_name": feature_name, "total_uses": count, "unique_users": unique_users, "trend_pct": trend_pct})
    items.sort(key=lambda item: item["total_uses"], reverse=True)
    return items


async def get_funnel(tenant_id: str, steps: list[str], db: AsyncSession) -> dict:
    normalized_steps = [_normalize_step(step) for step in steps]
    session_sets: dict[str, set[str]] = {}
    for original_step, normalized_step in zip(steps, normalized_steps, strict=False):
        result = await db.execute(
            select(distinct(Event.session_id)).where(
                Event.tenant_id == tenant_id,
                or_(
                    func.lower(func.replace(Event.event_type, " ", "_")) == normalized_step,
                    func.lower(func.replace(Event.feature_name, " ", "_")) == normalized_step,
                ),
            )
        )
        session_sets[original_step] = set(result.scalars().all())

    funnel_data = []
    first_count = 0
    last_count = 0
    for index, step in enumerate(steps):
        count = len(session_sets.get(step, set()))
        if index == 0:
            first_count = count
        last_count = count
        next_count = len(session_sets.get(steps[index + 1], set())) if index < len(steps) - 1 else count
        dropoff_pct = round(((count - next_count) / count) * 100, 2) if count and index < len(steps) - 1 else 0.0
        funnel_data.append({"step": step, "count": count, "dropoff_pct": max(dropoff_pct, 0.0)})
    overall_conversion = round((last_count / first_count) * 100, 2) if first_count else 0.0
    return {"funnel": funnel_data, "overall_conversion": overall_conversion}


async def get_tenant_comparison(tenant_id: str, db: AsyncSession) -> dict:
    tenants = (await db.execute(select(Tenant.id, Tenant.name).order_by(Tenant.id))).all()
    counts_result = await db.execute(select(Event.tenant_id, Event.feature_name, func.count(Event.id)).group_by(Event.tenant_id, Event.feature_name))
    feature_map: dict[str, dict[str, int]] = defaultdict(dict)
    for row_tenant_id, feature_name, count in counts_result.all():
        feature_map[str(feature_name)][str(row_tenant_id)] = int(count)
    tenant_names = [tenant.name for tenant in tenants]
    tenant_ids = [tenant.id for tenant in tenants]
    features = [{"feature_name": feature_name, "counts": {tenant_key: feature_map[feature_name].get(tenant_key, 0) for tenant_key in tenant_ids}} for feature_name in sorted(feature_map.keys())]
    return {"tenants": tenant_names, "features": features, "active_tenant_id": tenant_id}


async def get_feature_trend(tenant_id: str, feature_name: str, days: int, db: AsyncSession) -> list:
    start = (utcnow() - timedelta(days=days - 1)).replace(hour=0, minute=0, second=0, microsecond=0)
    result = await db.execute(
        select(func.date(Event.timestamp), func.count(Event.id))
        .where(Event.tenant_id == tenant_id, Event.feature_name == feature_name, Event.timestamp >= start)
        .group_by(func.date(Event.timestamp))
        .order_by(func.date(Event.timestamp))
    )
    counts = {str(date_value): int(count) for date_value, count in result.all()}
    return [{"date": (start + timedelta(days=offset)).date().isoformat(), "count": counts.get((start + timedelta(days=offset)).date().isoformat(), 0)} for offset in range(days)]
