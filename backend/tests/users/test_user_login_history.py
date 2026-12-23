"""Test user login history endpoint."""
import pytest


@pytest.mark.django_db
def test_login_history_endpoint(api_client, operator_user):
    login = api_client.post(
        "/api/auth/login/",
        {"email": operator_user.email, "password": "StrongPassword@2026!"},
        format="json",
    )
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
    hist = api_client.get("/api/auth/login-history/")
    assert hist.status_code == 200
    assert len(hist.data["results"]) >= 1
    assert hist.data["results"][0]["success"] is True
