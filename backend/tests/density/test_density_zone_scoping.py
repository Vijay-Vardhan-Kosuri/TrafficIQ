"""Test zone scoping on density records."""
import pytest
from apps.traffic_density.models import TrafficDensityRecord
from django.utils import timezone


@pytest.mark.django_db
def test_density_zone_scoping(zone_admin_client, camera, second_zone_camera):
    now = timezone.now()
    TrafficDensityRecord.objects.create(camera=camera, vehicle_count=10, density_score=25.0, density_level="moderate", interval_start=now, interval_end=now)
    TrafficDensityRecord.objects.create(camera=second_zone_camera, vehicle_count=25, density_score=75.0, density_level="critical", interval_start=now, interval_end=now)

    resp = zone_admin_client.get("/api/traffic/density/")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
    assert str(resp.data["results"][0]["camera"]) == str(camera.id)
