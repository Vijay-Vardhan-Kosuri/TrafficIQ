"""Test assigning a new role and zone scope to an existing user."""
import pytest


@pytest.mark.django_db
def test_assign_role_and_zone_scope(admin_client, operator_user, traffic_zone):
    resp = admin_client.post(
        f"/api/users/{operator_user.id}/assign-role/",
        {"role_slug": "traffic_admin", "zone_ids": [str(traffic_zone.id)]},
        format="json",
    )
    assert resp.status_code == 200
    assert resp.data["roles"][0]["slug"] == "traffic_admin"
    assert str(traffic_zone.id) in resp.data["allowed_zone_ids"]
