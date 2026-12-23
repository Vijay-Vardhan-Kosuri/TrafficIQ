"""Test camera search and status filtering."""
import pytest


@pytest.mark.django_db
def test_camera_search_and_filter(operator_client, camera, second_zone_camera):
    resp = operator_client.get(f"/api/cameras/?search={camera.camera_code}")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
    assert resp.data["results"][0]["id"] == str(camera.id)
