from pydantic import BaseModel

from app.schemas.tenant import TenantRead
from app.schemas.user import InviteUserRead


class TrackingUpdateRequest(BaseModel):
    tracking_enabled: bool


class RetentionUpdateRequest(BaseModel):
    data_retention_days: int


class InviteRequest(BaseModel):
    email: str
    role: str


class ApiKeyResponse(BaseModel):
    api_key: str


class SettingsResponse(BaseModel):
    tenant: TenantRead
    team_members: list[InviteUserRead]
    audit_log: list[dict]
