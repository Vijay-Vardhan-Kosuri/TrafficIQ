"""Test notifications listing, mark-read, and mark-all-read."""
import pytest
from apps.notifications.models import Notification


@pytest.mark.django_db
def test_notifications_mark_read_and_mark_all(operator_client, traffic_zone):
    n1 = Notification.objects.create(target_role_slug="traffic_operator", zone=traffic_zone, event_type="test", title="N1", message="M1")
    n2 = Notification.objects.create(target_role_slug="traffic_operator", zone=traffic_zone, event_type="test", title="N2", message="M2")

    r1 = operator_client.post(f"/api/notifications/{n1.id}/mark-read/")
    assert r1.status_code == 200
    assert r1.data["is_read"] is True

    r_all = operator_client.post("/api/notifications/mark-all-read/")
    assert r_all.status_code == 200
    assert r_all.data["marked_read"] == 1
    n2.refresh_from_db()
    assert n2.is_read is True
