"""Test camera heartbeat logging and offline notification generation."""
import pytest
from apps.notifications.models import Notification


@pytest.mark.django_db
def test_camera_offline_heartbeat_creates_notification(admin_client, camera):
    resp = admin_client.post(
        f"/api/cameras/{camera.id}/heartbeat/",
        {"status": "offline", "latency_ms": 0, "packet_loss_pct": 100.0},
        format="json",
    )
    assert resp.status_code == 201
    assert Notification.objects.filter(event_type="camera_offline", zone=camera.zone).exists()
