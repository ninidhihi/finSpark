import os

import pytest
from fastapi.testclient import TestClient

from app.main import app

requires_integration = pytest.mark.skipif(
    os.getenv("FEATUREPULSE_RUN_INTEGRATION_TESTS") != "1",
    reason="Set FEATUREPULSE_RUN_INTEGRATION_TESTS=1 to run integration tests.",
)


def _login_headers(client: TestClient) -> dict[str, str]:
    response = client.post("/api/auth/login", json={"email": "admin@banka.com", "password": "password123", "tenant_id": "T001"})
    token = response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@requires_integration
def test_recent_events_returns_wrapped_payload():
    client = TestClient(app)
    response = client.get("/api/events/recent", headers=_login_headers(client))
    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert isinstance(payload["data"]["events"], list)
