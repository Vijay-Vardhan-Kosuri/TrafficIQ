"""Test Super Admin has full access to roles, users, and settings."""
import pytest


@pytest.mark.django_db
def test_super_admin_full_access(admin_client):
    assert admin_client.get("/api/users/").status_code == 200
    assert admin_client.get("/api/roles/").status_code == 200
    assert admin_client.get("/api/settings/").status_code == 200
    assert admin_client.get("/api/audit-logs/").status_code == 200
