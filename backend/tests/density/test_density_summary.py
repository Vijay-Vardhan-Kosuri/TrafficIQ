"""Test camera-wise density summary endpoint."""
from datetime import timedelta

import pytest
from apps.traffic_density.models import TrafficDensityRecord
from django.utils import timezone


@pytest.mark.django_db
def test_density_summary_endpoint(analyst_client, camera):
    now = timezone.now()
    TrafficDensityRecord.objects.create(
        camera=camera, vehicle_count=14, density_score=40.0, density_level="high",
        interval_start=now - timedelta(minutes=5), interval_end=now,
    )
    resp = analyst_client.get("/api/traffic/density/summary/")
    assert resp.status_code == 200
    assert resp.data["average_density_score"] == 40.0
    assert len(resp.data["by_camera"]) == 1
