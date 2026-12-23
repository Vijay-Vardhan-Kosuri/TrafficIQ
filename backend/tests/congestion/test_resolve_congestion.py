"""Test resolving an active congestion event calculates duration."""
from datetime import timedelta

import pytest
from apps.congestion.models import CongestionEvent
from django.utils import timezone


@pytest.mark.django_db
def test_resolve_congestion_event(operator_client, camera):
    ev = CongestionEvent.objects.create(
        camera=camera,
        severity="severe",
        density_score=85.0,
        vehicle_accumulation=28,
        is_active=True,
        started_at=timezone.now() - timedelta(minutes=5),
    )
    resp = operator_client.post(f"/api/traffic/congestion/{ev.id}/resolve/")
    assert resp.status_code == 200
    assert resp.data["is_active"] is False
    assert resp.data["duration_seconds"] >= 290
