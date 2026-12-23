"""Test maintenance request creation and completion restores camera online."""
import pytest
from apps.cameras.models import Camera


@pytest.mark.django_db
def test_maintenance_request_lifecycle(engineer_client, camera):
    create_resp = engineer_client.post(
        "/api/maintenance/",
        {"camera": str(camera.id), "issue_type": "Power Supply", "priority": "urgent", "description": "Voltage drop"},
        format="json",
    )
    assert create_resp.status_code == 201
    camera.refresh_from_db()
    assert camera.status == Camera.STATUS_MAINTENANCE

    comp = engineer_client.post(f"/api/maintenance/{create_resp.data['id']}/complete/", {}, format="json")
    assert comp.status_code == 200
    camera.refresh_from_db()
    assert camera.status == Camera.STATUS_ONLINE
