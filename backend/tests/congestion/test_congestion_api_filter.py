"""Test congestion API list and severity filtering."""
import pytest
from apps.congestion.models import CongestionEvent
from django.utils import timezone


@pytest.mark.django_db
def test_congestion_api_filtering(operator_client, camera):
    now = timezone.now()
    CongestionEvent.objects.create(camera=camera, severity="heavy", density_score=66.0, vehicle_accumulation=20, started_at=now)
    CongestionEvent.objects.create(camera=camera, severity="slow", density_score=38.0, vehicle_accumulation=12, started_at=now)

    resp = operator_client.get("/api/traffic/congestion/?severity=heavy")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
