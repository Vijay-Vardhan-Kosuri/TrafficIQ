"""Test account lockout after repeated failed login attempts."""
import pytest


@pytest.mark.django_db
def test_account_locks_after_five_failed_logins(api_client, operator_user):
    for _ in range(5):
        api_client.post(
            "/api/auth/login/",
            {"email": operator_user.email, "password": "BadPassword!"},
            format="json",
        )
    resp = api_client.post(
        "/api/auth/login/",
        {"email": operator_user.email, "password": "StrongPassword@2026!"},
        format="json",
    )
    assert resp.status_code == 403
    operator_user.refresh_from_db()
    assert operator_user.is_locked is True
