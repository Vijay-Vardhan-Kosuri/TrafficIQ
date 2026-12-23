"""Security test: Public registration cannot escalate privileges to Super Admin."""
import pytest


@pytest.mark.django_db
def test_registration_cannot_escalate_privileges(api_client):
    resp = api_client.post(
        "/api/auth/register/",
        {
            "email": "attacker@traffic-iq.local",
            "username": "attacker1",
            "password": "ComplexPassword@2026!",
            "is_superuser": True,
            "is_staff": True,
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["user"]["is_superuser"] is False
    assert resp.data["user"]["roles"][0]["slug"] == "city_auditor"
