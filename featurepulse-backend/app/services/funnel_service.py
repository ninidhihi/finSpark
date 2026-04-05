from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app import utcnow
from app.models import Funnel, User
from app.services.analytics_service import get_funnel


async def create_funnel(tenant_id: str, name: str, steps: list[str], creator: User, db: AsyncSession) -> dict:
    funnel = Funnel(id=str(uuid4()), tenant_id=tenant_id, name=name, steps=steps, created_by=creator.id)
    db.add(funnel)
    await db.commit()
    await db.refresh(funnel)
    return {
        "id": funnel.id,
        "tenant_id": funnel.tenant_id,
        "name": funnel.name,
        "steps": funnel.steps,
        "created_by": funnel.created_by,
        "created_at": funnel.created_at,
    }


async def list_funnels(tenant_id: str, db: AsyncSession) -> list[dict]:
    result = await db.execute(select(Funnel).where(Funnel.tenant_id == tenant_id, Funnel.deleted_at.is_(None)).order_by(Funnel.created_at.desc()))
    return [{"id": funnel.id, "tenant_id": funnel.tenant_id, "name": funnel.name, "steps": funnel.steps, "created_by": funnel.created_by, "created_at": funnel.created_at} for funnel in result.scalars().all()]


async def get_funnel_results(tenant_id: str, funnel_id: str, db: AsyncSession) -> dict:
    funnel = await db.scalar(select(Funnel).where(Funnel.id == funnel_id, Funnel.tenant_id == tenant_id, Funnel.deleted_at.is_(None)))
    if funnel is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Funnel not found")
    return await get_funnel(tenant_id, funnel.steps, db)


async def delete_funnel(tenant_id: str, funnel_id: str, db: AsyncSession) -> dict:
    funnel = await db.scalar(select(Funnel).where(Funnel.id == funnel_id, Funnel.tenant_id == tenant_id, Funnel.deleted_at.is_(None)))
    if funnel is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Funnel not found")
    funnel.deleted_at = utcnow()
    await db.commit()
    return {"id": funnel.id, "deleted": True}
