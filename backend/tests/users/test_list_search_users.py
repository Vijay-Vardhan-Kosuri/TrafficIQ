"""Test Super Admin can list and search users."""
import pytest


@pytest.mark.django_db
def test_list_and_search_users(admin_client, operator_user):
    resp = admin_client.get(f"/api/users/?search={operator_user.username}")
    assert resp.status_code == 200
    assert resp.data["count"] >= 1
    assert any(u["email"] == operator_user.email for u in resp.data["results"])
