"""Test user activation and deactivation endpoints."""
import pytest


@pytest.mark.django_db
def test_deactivate_and_activate_user(admin_client, operator_user):
    deact = admin_client.post(f"/api/users/{operator_user.id}/deactivate/")
    assert deact.status_code == 200
    assert deact.data["is_active"] is False

    act = admin_client.post(f"/api/users/{operator_user.id}/activate/")
    assert act.status_code == 200
    assert act.data["is_active"] is True
