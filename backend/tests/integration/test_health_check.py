"""Test health check endpoint returns healthy status."""
import pytest


@pytest.mark.django_db
def test_health_check_endpoint(api_client):
    resp = api_client.get("/api/health/")
    assert resp.status_code == 200
    assert resp.data["status"] == "healthy"
    assert resp.data["database"] == "connected"
