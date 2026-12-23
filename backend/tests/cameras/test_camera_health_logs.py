"""Test camera health logs retrieval endpoint."""
import pytest


@pytest.mark.django_db
def test_camera_health_logs_endpoint(admin_client, operator_client, camera):
    admin_client.post(f"/api/cameras/{camera.id}/heartbeat/", {"status": "online", "latency_ms": 12.5}, format="json")
    resp = operator_client.get(f"/api/cameras/{camera.id}/health-logs/")
    assert resp.status_code == 200
    assert len(resp.data["results"]) == 1
    assert resp.data["results"][0]["latency_ms"] == 12.5
