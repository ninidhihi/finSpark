from datetime import datetime, timezone
from typing import Any

APP_VERSION = "1.0"
API_VERSION = "1.0.0"


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def build_response(data: Any, tenant_id: str | None = None, success: bool = True, error: Any = None) -> dict[str, Any]:
    return {
        "success": success,
        "data": data,
        "meta": {
            "tenant_id": tenant_id,
            "timestamp": utcnow().isoformat(),
            "version": APP_VERSION,
        },
        "error": error,
    }
