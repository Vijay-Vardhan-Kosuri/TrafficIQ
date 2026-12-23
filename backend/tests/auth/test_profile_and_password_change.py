"""Test profile retrieval, update, and password change."""
import pytest


@pytest.mark.django_db
def test_profile_update_and_change_password(operator_client, operator_user):
    patch_resp = operator_client.patch(
        "/api/auth/profile/",
        {"first_name": "UpdatedName", "department": "Signal Ops"},
        format="json",
    )
    assert patch_resp.status_code == 200
    assert patch_resp.data["first_name"] == "UpdatedName"

    pw_resp = operator_client.post(
        "/api/auth/change-password/",
        {"current_password": "StrongPassword@2026!", "new_password": "UpdatedStrong@2026!"},
        format="json",
    )
    assert pw_resp.status_code == 200
