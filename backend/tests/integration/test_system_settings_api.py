"""Test system settings list and update by Super Admin."""
import pytest


@pytest.mark.django_db
def test_system_settings_list_and_update(admin_client):
    lst = admin_client.get("/api/settings/")
    assert lst.status_code == 200
    assert lst.data["count"] >= 5
    first_id = lst.data["results"][0]["id"]
    patch = admin_client.patch(f"/api/settings/{first_id}/", {"description": "Updated description"}, format="json")
    assert patch.status_code == 200
    assert patch.data["description"] == "Updated description"
