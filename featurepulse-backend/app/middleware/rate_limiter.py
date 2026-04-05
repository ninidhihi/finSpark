import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request, status

RATE_LIMIT_STORAGE: dict[str, deque[float]] = defaultdict(deque)


def rate_limit_dependency(max_requests: int = 60, window_seconds: int = 60):
    async def dependency(request: Request) -> None:
        client_host = request.client.host if request.client else "unknown"
        route_key = f"{client_host}:{request.url.path}"
        timestamps = RATE_LIMIT_STORAGE[route_key]
        now = time.time()
        while timestamps and now - timestamps[0] > window_seconds:
            timestamps.popleft()
        if len(timestamps) >= max_requests:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")
        timestamps.append(now)

    return dependency
