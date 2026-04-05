from pydantic import BaseModel, ConfigDict

from app.schemas.user import UserRead


class LoginRequest(BaseModel):
    email: str
    password: str
    tenant_id: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenBundle(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserRead

    model_config = ConfigDict(from_attributes=True)
