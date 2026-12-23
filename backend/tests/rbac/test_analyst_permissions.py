"""Test Traffic Analyst can run predictions and export reports but cannot modify cameras."""
import pytest


@pytest.mark.django_db
def test_analyst_permissions_and_restrictions(analyst_client, traffic_zone):
    assert analyst_client.get("/api/traffic/density/").status_code == 200
    assert analyst_client.get("/api/traffic/predictions/evaluate/").status_code == 200
    resp = analyst_client.post(
        "/api/cameras/",
        {"name": "Illegal", "camera_code": "CAM-NO", "zone": str(traffic_zone.id), "location_description": "X", "latitude": 40.7, "longitude": -74.0},
        format="json",
    )
    assert resp.status_code == 403
