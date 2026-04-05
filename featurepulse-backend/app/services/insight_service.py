from datetime import timedelta

from sqlalchemy import distinct, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app import utcnow
from app.models import Event
from app.services.analytics_service import get_feature_trend


def _linear_slope(values: list[int]) -> float:
    n = len(values)
    if n < 2:
        return 0.0
    x_values = list(range(n))
    x_mean = sum(x_values) / n
    y_mean = sum(values) / n
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_values, values, strict=False))
    denominator = sum((x - x_mean) ** 2 for x in x_values)
    return numerator / denominator if denominator else 0.0


async def generate_insights(tenant_id: str, db: AsyncSession) -> list[dict]:
    now = utcnow()
    this_week_start = now - timedelta(days=7)
    last_week_start = now - timedelta(days=14)
    last_30_days = now - timedelta(days=30)
    this_week = await db.execute(select(Event.feature_name, func.count(Event.id)).where(Event.tenant_id == tenant_id, Event.timestamp >= this_week_start).group_by(Event.feature_name))
    last_week = await db.execute(select(Event.feature_name, func.count(Event.id)).where(Event.tenant_id == tenant_id, Event.timestamp >= last_week_start, Event.timestamp < this_week_start).group_by(Event.feature_name))
    this_week_map = {row[0]: int(row[1]) for row in this_week.all()}
    last_week_map = {row[0]: int(row[1]) for row in last_week.all()}

    insights: list[dict] = []
    anomaly_candidates = []
    for feature_name, previous_count in last_week_map.items():
        current_count = this_week_map.get(feature_name, 0)
        if previous_count > 0:
            drop_pct = ((previous_count - current_count) / previous_count) * 100
            if drop_pct > 30:
                anomaly_candidates.append((feature_name, round(drop_pct, 2)))
    if anomaly_candidates:
        top_anomaly = sorted(anomaly_candidates, key=lambda item: item[1], reverse=True)[0]
        insights.append({"type": "anomaly", "title": f"{top_anomaly[0]} usage dropped by {top_anomaly[1]:.0f}% this week", "description": f"{top_anomaly[0]} shows a material week-over-week decline and needs immediate investigation.", "severity": "critical", "feature_names": [top_anomaly[0]], "metric": top_anomaly[1]})

    features_result = await db.execute(select(distinct(Event.feature_name)).where(Event.tenant_id == tenant_id, Event.timestamp >= last_30_days))
    features = [row[0] for row in features_result.all()]
    best_growth_feature = None
    best_growth_pct = 0.0
    for feature_name in features:
        trend = await get_feature_trend(tenant_id, feature_name, 30, db)
        values = [point["count"] for point in trend]
        slope = _linear_slope(values)
        baseline = max(sum(values) / len(values), 1) if values else 1
        projected_growth = max((slope * 30 / baseline) * 100, 0)
        if projected_growth > best_growth_pct:
            best_growth_pct = round(projected_growth, 2)
            best_growth_feature = feature_name
    if best_growth_feature:
        insights.append({"type": "prediction", "title": f"{best_growth_feature} is predicted to grow {best_growth_pct:.0f}% next month", "description": f"{best_growth_feature} has the strongest positive 30-day slope among tracked features.", "severity": "info", "feature_names": [best_growth_feature], "metric": best_growth_pct})

    unused_result = await db.execute(select(Event.feature_name, func.count(Event.id)).where(Event.tenant_id == tenant_id, Event.timestamp >= last_30_days).group_by(Event.feature_name))
    unused_features = [row[0] for row in unused_result.all() if int(row[1]) < 10]
    if unused_features:
        insights.append({"type": "unused", "title": "Underused features detected", "description": f"{', '.join(unused_features)} have fewer than 10 uses in the last 30 days.", "severity": "warning", "feature_names": unused_features, "metric": len(unused_features)})
    return insights
