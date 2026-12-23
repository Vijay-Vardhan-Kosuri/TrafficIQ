"""Test unsupported prediction horizon returns 400."""
import pytest


@pytest.mark.django_db
def test_invalid_prediction_horizon_rejected(analyst_client, camera):
    resp = analyst_client.post(
        "/api/traffic/predictions/generate/",
        {"camera_id": str(camera.id), "horizon_minutes": 999},
        format="json",
    )
    assert resp.status_code == 400
