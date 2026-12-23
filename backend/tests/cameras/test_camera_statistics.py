"""Test camera statistics endpoint."""
import pytest


@pytest.mark.django_db
def test_camera_statistics_endpoint(operator_client, camera):
    resp = operator_client.get(f"/api/cameras/{camera.id}/statistics/")
    assert resp.status_code == 200
    assert resp.data["camera_code"] == camera.camera_code
    assert "total_detections" in resp.data
