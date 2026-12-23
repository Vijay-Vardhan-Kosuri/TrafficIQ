"""Test invalid RTSP URL and coordinates are rejected."""
import pytest


@pytest.mark.django_db
def test_invalid_camera_rtsp_and_coordinates_rejected(admin_client, traffic_zone):
    resp = admin_client.post(
        "/api/cameras/",
        {
            "name": "Bad Cam",
            "camera_code": "CAM-BAD-01",
            "zone": str(traffic_zone.id),
            "location_description": "Nowhere",
            "latitude": 140.0,
            "longitude": -74.0,
            "stream_type": "rtsp",
            "stream_url": "ftp://invalid-scheme/stream",
        },
        format="json",
    )
    assert resp.status_code == 400
