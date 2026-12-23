"""Test dynamic role creation and permission assignment."""
import pytest


@pytest.mark.django_db
def test_create_custom_role_and_assign_permissions(admin_client):
    create_resp = admin_client.post(
        "/api/roles/",
        {"name": "Night Shift Monitor", "slug": "night_monitor", "description": "Night operations"},
        format="json",
    )
    assert create_resp.status_code == 201
    role_id = create_resp.data["id"]

    assign_resp = admin_client.post(
        f"/api/roles/{role_id}/permissions/",
        {"permission_codes": ["dashboard.view", "cameras.view"]},
        format="json",
    )
    assert assign_resp.status_code == 200
    assert "dashboard.view" in assign_resp.data["effective_permissions"]
    assert "cameras.view" in assign_resp.data["effective_permissions"]
