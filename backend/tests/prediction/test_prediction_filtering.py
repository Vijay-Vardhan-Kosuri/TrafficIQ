"""Test prediction filtering by camera and horizon."""
import pytest


@pytest.mark.django_db
def test_prediction_filtering_by_horizon(analyst_client, camera):
    analyst_client.post("/api/traffic/predictions/generate/", {"camera_id": str(camera.id), "horizon_minutes": 15}, format="json")
    analyst_client.post("/api/traffic/predictions/generate/", {"camera_id": str(camera.id), "horizon_minutes": 60}, format="json")
    resp = analyst_client.get("/api/traffic/predictions/?horizon_minutes=15")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
