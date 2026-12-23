"""End-to-end test: Camera offline heartbeat -> Maintenance ticket -> Resolution -> Camera online."""
import pytest


@pytest.mark.django_db
def test_e2e_camera_maintenance_recovery(admin_client, engineer_client, camera):
    hb = admin_client.post(f"/api/cameras/{camera.id}/heartbeat/", {"status": "offline"}, format="json")
    assert hb.status_code == 201

    ticket = engineer_client.post(
        "/api/maintenance/",
        {"camera": str(camera.id), "issue_type": "Network", "priority": "high", "description": "Link down"},
        format="json",
    )
    assert ticket.status_code == 201

    comp = engineer_client.post(f"/api/maintenance/{ticket.data['id']}/complete/", {}, format="json")
    assert comp.status_code == 200
    cam_resp = engineer_client.get(f"/api/cameras/{camera.id}/")
    assert cam_resp.data["status"] == "online"
