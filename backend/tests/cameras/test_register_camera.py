"""Test registering a new CCTV camera with valid payload."""
import pytest


@pytest.mark.django_db
def test_register_camera_success(admin_client, traffic_zone):
    resp = admin_client.post(
        "/api/cameras/",
        {
            "name": "East Corridor Cam",
            "camera_code": "CAM-EAST-01",
            "zone": str(traffic_zone.id),
            "location_description": "East & 4th",
            "latitude": 40.715,
            "longitude": -74.002,
            "stream_type": "rtsp",
            "stream_url": "rtsp://camuser:secret99@10.0.0.50:554/live",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["camera_code"] == "CAM-EAST-01"
    assert "secret99" not in str(resp.data)
