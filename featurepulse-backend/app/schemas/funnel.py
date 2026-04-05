from datetime import datetime

from pydantic import BaseModel, Field


class FunnelCreate(BaseModel):
    name: str
    steps: list[str] = Field(min_length=2)


class FunnelRead(BaseModel):
    id: str
    tenant_id: str
    name: str
    steps: list[str]
    created_by: str
    created_at: datetime
