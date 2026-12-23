"""Test camera credentials are never exposed in API responses."""
import pytest


@pytest.mark.django_db
def test_camera_credentials_masked_in_api(operator_client, camera):
    resp = operator_client.get(f"/api/cameras/{camera.id}/")
    assert resp.status_code == 200
    assert "SuperSecretPass" not in str(resp.data)
    assert "stream_password" not in resp.data
    assert "***:***" in resp.data["masked_stream_url"]
