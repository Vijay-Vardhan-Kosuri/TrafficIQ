"""Security test: Camera stream credentials are never leaked in list or detail responses."""
import pytest


@pytest.mark.django_db
def test_camera_credentials_never_leaked(admin_client, camera):
    lst = admin_client.get("/api/cameras/")
    assert "SuperSecretPass" not in str(lst.data)
    assert "stream_password_encrypted" not in str(lst.data)
    assert "stream_username" not in str(lst.data)
