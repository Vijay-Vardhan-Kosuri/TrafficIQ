"""Test Super Admin can create a new user with an operational role."""
import pytest


@pytest.mark.django_db
def test_admin_create_user_with_role(admin_client, rbac_roles):
    resp = admin_client.post(
        "/api/users/",
        {
            "email": "created_op@traffic-iq.local",
            "username": "created_op",
            "password": "ComplexPassword@2026!",
            "first_name": "Sam",
            "last_name": "Lee",
            "role_slug": "traffic_operator",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["email"] == "created_op@traffic-iq.local"
