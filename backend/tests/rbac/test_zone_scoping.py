"""Test zone-scoped access prevents reading resources outside assigned zones."""
import pytest


@pytest.mark.django_db
def test_zone_admin_cannot_access_other_zone_cameras(zone_admin_client, camera, second_zone_camera):
    list_resp = zone_admin_client.get("/api/cameras/")
    assert list_resp.status_code == 200
    ids = [c["id"] for c in list_resp.data["results"]]
    assert str(camera.id) in ids
    assert str(second_zone_camera.id) not in ids

    detail_resp = zone_admin_client.get(f"/api/cameras/{second_zone_camera.id}/")
    assert detail_resp.status_code == 404
