from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TenantRead(BaseModel):
    id: str
    name: str
    plan: str
    tracking_enabled: bool
    data_retention_days: int
    storage_type: str
    api_key_preview: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
