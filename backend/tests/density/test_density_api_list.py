"""Test traffic density API list and camera filter."""
from datetime import timedelta

import pytest
from apps.traffic_density.models import TrafficDensityRecord
from django.utils import timezone


@pytest.mark.django_db
def test_density_api_list_and_filter(operator_client, camera):
    now = timezone.now()
    TrafficDensityRecord.objects.create(
        camera=camera, vehicle_count=18, density_score=51.4, density_level="high",
        interval_start=now - timedelta(minutes=10), interval_end=now,
    )
    resp = operator_client.get(f"/api/traffic/density/?camera={camera.id}")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
    assert resp.data["results"][0]["density_level"] == "high"
