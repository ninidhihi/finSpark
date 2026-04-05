from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import build_response
from app.database import get_db
from app.models import AuditLog, Tenant, User, UserRole
from app.middleware.auth_middleware import get_current_active_user
from app.schemas.settings import InviteRequest, RetentionUpdateRequest, TrackingUpdateRequest
from app.services.auth_service import hash_password
from app.services.pii_service import mask_email

router = APIRouter(prefix="/settings", tags=["settings"])


def _mask_api_key(api_key: str) -> str:
    if len(api_key) <= 12:
        return api_key
    return f"{api_key[:8]}{'*' * 6}{api_key[-4:]}"


def _display_name_from_email(email: str) -> str:
    local = email.split("@", 1)[0].replace(".", " ").replace("_", " ")
    return " ".join(part.capitalize() for part in local.split()) or "Team Member"


async def _load_settings_payload(tenant_id: str, db: AsyncSession) -> dict:
    tenant = await db.scalar(select(Tenant).where(Tenant.id == tenant_id))
    team_members = (await db.execute(select(User).where(User.tenant_id == tenant_id).order_by(User.created_at.asc()))).scalars().all()
    audit_log = (await db.execute(select(AuditLog).where(AuditLog.tenant_id == tenant_id).order_by(AuditLog.timestamp.desc()).limit(50))).scalars().all()
    member_lookup = {member.id: mask_email(member.email) for member in team_members}
    return {
        "tenant": {
            "id": tenant.id,
            "name": tenant.name,
            "plan": tenant.plan.value,
            "tracking_enabled": tenant.tracking_enabled,
            "data_retention_days": tenant.data_retention_days,
            "storage_type": tenant.storage_type.value,
            "api_key_preview": _mask_api_key(tenant.api_key),
            "created_at": tenant.created_at,
            "updated_at": tenant.updated_at,
        },
        "team_members": [
            {"id": member.id, "tenant_id": member.tenant_id, "name": _display_name_from_email(member.email), "email": mask_email(member.email), "role": member.role.value, "is_active": member.is_active, "created_at": member.created_at}
            for member in team_members
        ],
        "audit_log": [
            {"id": entry.id, "actor": member_lookup.get(entry.user_id, entry.user_id), "action": entry.action, "entity_type": entry.entity_type, "entity_id": entry.entity_id, "old_value": entry.old_value, "new_value": entry.new_value, "ip_address": entry.ip_address, "timestamp": entry.timestamp}
            for entry in audit_log
        ],
    }


@router.get("/")
async def get_settings(user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return build_response(await _load_settings_payload(user.tenant_id, db), tenant_id=user.tenant_id)


@router.patch("/tracking")
async def update_tracking(payload: TrackingUpdateRequest, request: Request, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    tenant = await db.scalar(select(Tenant).where(Tenant.id == user.tenant_id))
    old_value = tenant.tracking_enabled
    tenant.tracking_enabled = payload.tracking_enabled
    db.add(AuditLog(id=str(uuid4()), tenant_id=user.tenant_id, user_id=user.id, action="update_tracking", entity_type="tenant", entity_id=tenant.id, old_value={"tracking_enabled": old_value}, new_value={"tracking_enabled": tenant.tracking_enabled}, ip_address=request.client.host if request.client else None))
    await db.commit()
    return build_response({"tracking_enabled": tenant.tracking_enabled}, tenant_id=user.tenant_id)


@router.patch("/retention")
async def update_retention(payload: RetentionUpdateRequest, request: Request, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    if payload.data_retention_days not in {30, 60, 90}:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Retention must be 30, 60, or 90 days")
    tenant = await db.scalar(select(Tenant).where(Tenant.id == user.tenant_id))
    old_value = tenant.data_retention_days
    tenant.data_retention_days = payload.data_retention_days
    db.add(AuditLog(id=str(uuid4()), tenant_id=user.tenant_id, user_id=user.id, action="update_retention", entity_type="tenant", entity_id=tenant.id, old_value={"data_retention_days": old_value}, new_value={"data_retention_days": tenant.data_retention_days}, ip_address=request.client.host if request.client else None))
    await db.commit()
    return build_response({"data_retention_days": tenant.data_retention_days}, tenant_id=user.tenant_id)


@router.post("/api-key/regenerate")
async def regenerate_api_key(request: Request, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    tenant = await db.scalar(select(Tenant).where(Tenant.id == user.tenant_id))
    old_preview = _mask_api_key(tenant.api_key)
    new_key = f"fp_{tenant.id.lower()}_{uuid4().hex}"
    tenant.api_key = new_key
    db.add(AuditLog(id=str(uuid4()), tenant_id=user.tenant_id, user_id=user.id, action="regenerate_api_key", entity_type="tenant", entity_id=tenant.id, old_value={"api_key_preview": old_preview}, new_value={"api_key_preview": _mask_api_key(new_key)}, ip_address=request.client.host if request.client else None))
    await db.commit()
    return build_response({"api_key": new_key}, tenant_id=user.tenant_id)


@router.post("/team/invite")
async def invite_team_member(payload: InviteRequest, request: Request, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    try:
        role = UserRole(payload.role)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Role must be admin, analyst, or viewer") from exc
    temporary_password = uuid4().hex[:12]
    invited_user = User(id=str(uuid4()), tenant_id=user.tenant_id, email=payload.email, hashed_password=hash_password(temporary_password), role=role, is_active=False)
    db.add(invited_user)
    db.add(AuditLog(id=str(uuid4()), tenant_id=user.tenant_id, user_id=user.id, action="invite_team_member", entity_type="user", entity_id=invited_user.id, old_value=None, new_value={"email": payload.email, "role": payload.role}, ip_address=request.client.host if request.client else None))
    await db.commit()
    return build_response({"user_id": invited_user.id, "email": mask_email(invited_user.email), "role": invited_user.role.value, "temporary_password": temporary_password}, tenant_id=user.tenant_id)
