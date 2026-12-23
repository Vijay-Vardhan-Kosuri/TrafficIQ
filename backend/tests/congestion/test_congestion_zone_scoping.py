"""Test congestion zone scoping."""
import pytest
from apps.congestion.models import CongestionEvent
from django.utils import timezone


@pytest.mark.django_db
def test_congestion_zone_scoping(zone_admin_client, camera, second_zone_camera):
    now = timezone.now()
    CongestionEvent.objects.create(camera=camera, severity="heavy", density_score=65.0, started_at=now)
    CongestionEvent.objects.create(camera=second_zone_camera, severity="severe", density_score=90.0, started_at=now)
    resp = zone_admin_client.get("/api/traffic/congestion/")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
