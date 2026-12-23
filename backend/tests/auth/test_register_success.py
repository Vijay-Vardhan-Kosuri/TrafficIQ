"""Test user registration success and default role assignment."""
import pytest


@pytest.mark.django_db
def test_register_creates_user_with_auditor_role(api_client):
    resp = api_client.post(
        "/api/auth/register/",
        {
            "email": "newuser@traffic-iq.local",
            "username": "newuser1",
            "password": "ComplexPassword@2026!",
            "confirm_password": "ComplexPassword@2026!",
            "first_name": "Alex",
            "last_name": "Morgan",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["user"]["email"] == "newuser@traffic-iq.local"
    assert resp.data["user"]["roles"][0]["slug"] == "city_auditor"
    assert "verification_token" in resp.data
