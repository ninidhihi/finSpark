from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    feature_name: str
    user_id: str
    session_id: str
    channel: str
    event_type: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime | None = None


class EventBatchRequest(BaseModel):
    events: list[EventCreate]


class EventResponse(BaseModel):
    id: str
    tenant_id: str
    feature_name: str
    user_id: str
    session_id: str
    channel: str
    event_type: str
    metadata: dict[str, Any]
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)
