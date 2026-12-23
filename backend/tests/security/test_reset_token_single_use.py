"""Security test: Password reset tokens are single-use and cannot be replayed."""
import pytest
from apps.accounts.models import PasswordResetToken


@pytest.mark.django_db
def test_password_reset_token_single_use(api_client, operator_user):
    token_obj = PasswordResetToken.create_for_user(operator_user)
    r1 = api_client.post("/api/auth/password-reset/confirm/", {"token": token_obj.token, "new_password": "NewPassword@2026!"}, format="json")
    assert r1.status_code == 200

    r2 = api_client.post("/api/auth/password-reset/confirm/", {"token": token_obj.token, "new_password": "AnotherPassword@2026!"}, format="json")
    assert r2.status_code == 400
