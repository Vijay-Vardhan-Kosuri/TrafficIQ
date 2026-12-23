"""Test generating predictions via API for 15, 30, and 60 min horizons."""
import pytest


@pytest.mark.django_db
@pytest.mark.parametrize("horizon", [15, 30, 60])
def test_generate_prediction_horizons(analyst_client, camera, horizon):
    resp = analyst_client.post(
        "/api/traffic/predictions/generate/",
        {"camera_id": str(camera.id), "horizon_minutes": horizon},
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["horizon_minutes"] == horizon
    assert 0.0 <= resp.data["predicted_density"] <= 100.0
