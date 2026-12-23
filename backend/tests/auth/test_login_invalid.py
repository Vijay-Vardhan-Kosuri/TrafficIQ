"""Test login rejects invalid credentials and tracks failed attempts."""
import pytest
from apps.accounts.models import LoginHistory


@pytest.mark.django_db
def test_login_invalid_password_returns_401_and_increments_failures(api_client, operator_user):
    resp = api_client.post(
        "/api/auth/login/",
        {"email": operator_user.email, "password": "WrongPassword!"},
        format="json",
    )
    assert resp.status_code == 401
    operator_user.refresh_from_db()
    assert operator_user.failed_login_attempts == 1
    assert LoginHistory.objects.filter(email_attempted=operator_user.email, success=False).exists()
