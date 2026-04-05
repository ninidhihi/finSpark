from datetime import datetime

from pydantic import BaseModel


class FeatureListItem(BaseModel):
    feature_name: str
    total_uses: int
    unique_users: int
    avg_session_time: float
    last_used_at: datetime | None
    status: str
    flagged_for_removal: bool


class FeatureDetailResponse(FeatureListItem):
    trend: list[dict[str, int | str]]
    top_user_segments: list[str]
    ai_insight: dict[str, str]


class FeatureToggleFlagResponse(BaseModel):
    feature_name: str
    flagged_for_removal: bool
