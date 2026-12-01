
"""Tests for the backend root and health-check endpoints."""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root_endpoint():
    """Return application metadata from the root endpoint."""
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "Agent Development Lab"


def test_health_endpoint():
    """Return a healthy status from the API health endpoint."""
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
