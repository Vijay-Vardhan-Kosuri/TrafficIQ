"""Test email verification token flow."""
import pytest
from apps.accounts.models import EmailVerificationToken


@pytest.mark.django_db
def test_email_verification_marks_user_verified(api_client):
    reg = api_client.post(
        "/api/auth/register/",
        {
            "email": "verify@traffic-iq.local",
            "username": "verify_u",
            "password": "ComplexPassword@2026!",
        },
        format="json",
    )
    token = reg.data["verification_token"]
    resp = api_client.post("/api/auth/verify-email/", {"token": token}, format="json")
    assert resp.status_code == 200
    assert EmailVerificationToken.objects.get(token=token).user.is_verified is True
