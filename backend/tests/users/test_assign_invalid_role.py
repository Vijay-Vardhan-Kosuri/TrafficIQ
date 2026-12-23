"""Test assigning invalid role returns 404."""
import pytest


@pytest.mark.django_db
def test_assign_nonexistent_role_returns_404(admin_client, operator_user):
    resp = admin_client.post(
        f"/api/users/{operator_user.id}/assign-role/",
        {"role_slug": "nonexistent_role"},
        format="json",
    )
    assert resp.status_code == 404
