"""Test traffic incident creation, notification trigger, and resolution."""
import pytest
from apps.notifications.models import Notification


@pytest.mark.django_db
def test_incident_lifecycle_and_notification(operator_client, traffic_zone, camera):
    create_resp = operator_client.post(
        "/api/incidents/",
        {
            "title": "Stalled Truck on Lane 2",
            "incident_type": "breakdown",
            "severity": "high",
            "zone": str(traffic_zone.id),
            "camera": str(camera.id),
            "description": "Heavy truck stalled blocking center lane.",
        },
        format="json",
    )
    assert create_resp.status_code == 201
    inc_id = create_resp.data["id"]
    assert Notification.objects.filter(event_type="incident_reported", zone=traffic_zone).exists()

    res_resp = operator_client.post(f"/api/incidents/{inc_id}/resolve/", {"resolution_notes": "Cleared"}, format="json")
    assert res_resp.status_code == 200
    assert res_resp.data["status"] == "resolved"
