"""Test registration rejects mismatched passwords and weak passwords."""
import pytest


@pytest.mark.django_db
def test_register_rejects_mismatched_passwords(api_client):
    resp = api_client.post(
        "/api/auth/register/",
        {
            "email": "mismatch@traffic-iq.local",
            "username": "mismatch1",
            "password": "ComplexPassword@2026!",
            "confirm_password": "DifferentPassword@2026!",
        },
        format="json",
    )
    assert resp.status_code == 400


@pytest.mark.django_db
def test_register_rejects_weak_password(api_client):
    resp = api_client.post(
        "/api/auth/register/",
        {
            "email": "weak@traffic-iq.local",
            "username": "weak1",
            "password": "123",
            "confirm_password": "123",
        },
        format="json",
    )
    assert resp.status_code == 400
