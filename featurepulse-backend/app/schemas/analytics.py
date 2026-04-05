from pydantic import BaseModel


class KpiResponse(BaseModel):
    total_events_today: int
    active_features: int
    unused_features: int
    dropoff_rate: float


class FeatureUsageItem(BaseModel):
    feature_name: str
    total_uses: int
    unique_users: int
    trend_pct: float


class FunnelStepResult(BaseModel):
    step: str
    count: int
    dropoff_pct: float


class FunnelResult(BaseModel):
    funnel: list[FunnelStepResult]
    overall_conversion: float


class TenantComparisonFeature(BaseModel):
    feature_name: str
    counts: dict[str, int]


class TenantComparisonResponse(BaseModel):
    tenants: list[str]
    features: list[TenantComparisonFeature]


class FeatureTrendPoint(BaseModel):
    date: str
    count: int
