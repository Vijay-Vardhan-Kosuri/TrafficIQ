"""Test logout blacklists refresh token."""
import pytest


@pytest.mark.django_db
def test_logout_blacklists_refresh_token(api_client, operator_user):
    login_resp = api_client.post(
        "/api/auth/login/",
        {"email": operator_user.email, "password": "StrongPassword@2026!"},
        format="json",
    )
    access = login_resp.data["access"]
    refresh = login_resp.data["refresh"]

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    logout_resp = api_client.post("/api/auth/logout/", {"refresh": refresh}, format="json")
    assert logout_resp.status_code == 200

    refresh_resp = api_client.post("/api/auth/token/refresh/", {"refresh": refresh}, format="json")
    assert refresh_resp.status_code == 401
