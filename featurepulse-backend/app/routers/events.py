from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app import build_response
from app.database import get_db
from app.middleware.auth_middleware import get_current_active_user
from app.middleware.rate_limiter import rate_limit_dependency
from app.schemas.event import EventBatchRequest, EventCreate
from app.services.event_service import create_events, get_recent_events

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/batch", dependencies=[Depends(rate_limit_dependency(120, 60))])
async def create_event_batch(payload: EventBatchRequest, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    events = await create_events(user.tenant_id, [event.model_dump() for event in payload.events], db)
    return build_response({"count": len(events)}, tenant_id=user.tenant_id)


@router.post("/single", dependencies=[Depends(rate_limit_dependency(240, 60))])
async def create_single_event(payload: EventCreate, user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    events = await create_events(user.tenant_id, [payload.model_dump()], db)
    return build_response({"count": len(events), "event_id": events[0].id}, tenant_id=user.tenant_id)


@router.get("/recent")
async def recent_events(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user=Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    events, total = await get_recent_events(user.tenant_id, page, page_size, db)
    return build_response({"events": events, "page": page, "page_size": page_size, "total": total}, tenant_id=user.tenant_id)
