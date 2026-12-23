"""Test camera deactivation and soft delete."""
import pytest
from apps.cameras.models import Camera


@pytest.mark.django_db
def test_deactivate_and_soft_delete_camera(admin_client, camera):
    deact = admin_client.post(f"/api/cameras/{camera.id}/deactivate/")
    assert deact.status_code == 200
    assert deact.data["is_active"] is False
    assert deact.data["status"] == Camera.STATUS_OFFLINE

    del_resp = admin_client.delete(f"/api/cameras/{camera.id}/")
    assert del_resp.status_code == 204
    assert not Camera.objects.filter(id=camera.id).exists()
    assert Camera.all_objects.filter(id=camera.id, is_deleted=True).exists()
