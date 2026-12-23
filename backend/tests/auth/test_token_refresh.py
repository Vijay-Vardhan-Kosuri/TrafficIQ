"""Test JWT token refresh flow."""
import pytest


@pytest.mark.django_db
def test_token_refresh_returns_new_access_token(api_client, operator_user):
    login_resp = api_client.post(
        "/api/auth/login/",
        {"email": operator_user.email, "password": "StrongPassword@2026!"},
        format="json",
    )
    refresh = login_resp.data["refresh"]
    resp = api_client.post("/api/auth/token/refresh/", {"refresh": refresh}, format="json")
    assert resp.status_code == 200
    assert "access" in resp.data
