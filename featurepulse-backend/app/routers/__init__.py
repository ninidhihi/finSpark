from app.routers.analytics import router as analytics_router
from app.routers.auth import router as auth_router
from app.routers.events import router as events_router
from app.routers.features import router as features_router
from app.routers.funnels import router as funnels_router
from app.routers.insights import router as insights_router
from app.routers.settings import router as settings_router

__all__ = [
    "analytics_router",
    "auth_router",
    "events_router",
    "features_router",
    "funnels_router",
    "insights_router",
    "settings_router",
]
