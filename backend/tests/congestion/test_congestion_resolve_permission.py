"""Test auditor cannot resolve congestion events."""
import pytest
from apps.congestion.models import CongestionEvent
from django.utils import timezone


@pytest.mark.django_db
def test_auditor_cannot_resolve_congestion(auditor_client, camera):
    ev = CongestionEvent.objects.create(
        camera=camera, severity="heavy", density_score=65.0, vehicle_accumulation=20, started_at=timezone.now()
    )
    resp = auditor_client.post(f"/api/traffic/congestion/{ev.id}/resolve/")
    assert resp.status_code == 403
