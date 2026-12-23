"""Test updating camera metadata and status."""
import pytest


@pytest.mark.django_db
def test_update_camera_details(admin_client, camera):
    resp = admin_client.patch(
        f"/api/cameras/{camera.id}/",
        {"name": "Updated Mast Cam", "fps": 30},
        format="json",
    )
    assert resp.status_code == 200
    assert resp.data["name"] == "Updated Mast Cam"
    assert resp.data["fps"] == 30
