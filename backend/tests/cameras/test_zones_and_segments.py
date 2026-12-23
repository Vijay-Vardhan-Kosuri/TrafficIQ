"""Test TrafficZone and RoadSegment CRUD operations."""
import pytest


@pytest.mark.django_db
def test_zone_and_road_segment_creation(admin_client):
    z_resp = admin_client.post(
        "/api/zones/",
        {"name": "North Loop", "code": "ZONE-NL", "city": "Metro", "center_lat": 40.75, "center_lng": -73.98},
        format="json",
    )
    assert z_resp.status_code == 201
    zone_id = z_resp.data["id"]

    r_resp = admin_client.post(
        "/api/road-segments/",
        {
            "zone": zone_id,
            "name": "North Loop Westbound",
            "road_code": "RD-NL-01",
            "lanes_count": 3,
            "speed_limit_kmh": 55,
            "start_lat": 40.75,
            "start_lng": -73.98,
            "end_lat": 40.752,
            "end_lng": -73.975,
        },
        format="json",
    )
    assert r_resp.status_code == 201
