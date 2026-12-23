"""Test password reset request and confirmation workflow."""
import pytest
from apps.accounts.models import PasswordResetToken


@pytest.mark.django_db
def test_password_reset_flow(api_client, operator_user):
    req_resp = api_client.post("/api/auth/password-reset/", {"email": operator_user.email}, format="json")
    assert req_resp.status_code == 200

    token_obj = PasswordResetToken.objects.filter(user=operator_user).first()
    assert token_obj is not None

    confirm_resp = api_client.post(
        "/api/auth/password-reset/confirm/",
        {"token": token_obj.token, "new_password": "BrandNewPassword@2026!"},
        format="json",
    )
    assert confirm_resp.status_code == 200

    login_resp = api_client.post(
        "/api/auth/login/",
        {"email": operator_user.email, "password": "BrandNewPassword@2026!"},
        format="json",
    )
    assert login_resp.status_code == 200
