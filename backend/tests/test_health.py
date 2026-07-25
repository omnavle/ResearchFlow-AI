"""
Basic smoke tests. Run with: pytest

These are intentionally minimal - they demonstrate the testing pattern
(FastAPI TestClient + mocking external services) so the project is easy
to extend with real coverage later.
"""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
