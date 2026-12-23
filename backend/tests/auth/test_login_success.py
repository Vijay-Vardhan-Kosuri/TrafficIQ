"""Test login with valid credentials issues JWT pair and records history."""
import pytest
from apps.accounts.models import LoginHistory


@pytest.mark.django_db
def test_login_issues_jwt_and_records_history(api_client, operator_user):
    resp = api_client.post(
        "/api/auth/login/",
        {"email": operator_user.email, "password": "StrongPassword@2026!"},
        format="json",
    )
    assert resp.status_code == 200
    assert "access" in resp.data
    assert "refresh" in resp.data
    assert resp.data["user"]["email"] == operator_user.email
    assert LoginHistory.objects.filter(user=operator_user, success=True).exists()
