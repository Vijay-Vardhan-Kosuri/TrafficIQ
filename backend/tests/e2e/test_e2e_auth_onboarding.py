"""End-to-end test: Register -> Verify Email -> Login -> View Dashboard -> Logout."""
import pytest


@pytest.mark.django_db
def test_e2e_auth_onboarding_flow(api_client):
    reg = api_client.post(
        "/api/auth/register/",
        {"email": "e2e_user@traffic-iq.local", "username": "e2e_user", "password": "ComplexPassword@2026!"},
        format="json",
    )
    assert reg.status_code == 201
    ver = api_client.post("/api/auth/verify-email/", {"token": reg.data["verification_token"]}, format="json")
    assert ver.status_code == 200

    login = api_client.post("/api/auth/login/", {"email": "e2e_user@traffic-iq.local", "password": "ComplexPassword@2026!"}, format="json")
    assert login.status_code == 200
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")

    dash = api_client.get("/api/dashboard/overview/")
    assert dash.status_code == 200

    out = api_client.post("/api/auth/logout/", {"refresh": login.data["refresh"]}, format="json")
    assert out.status_code == 200
