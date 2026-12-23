"""Test auditor can view predictions but cannot trigger generation."""
import pytest


@pytest.mark.django_db
def test_auditor_cannot_generate_prediction(auditor_client, camera):
    assert auditor_client.get("/api/traffic/predictions/").status_code == 200
    resp = auditor_client.post(
        "/api/traffic/predictions/generate/",
        {"camera_id": str(camera.id), "horizon_minutes": 30},
        format="json",
    )
    assert resp.status_code == 403
