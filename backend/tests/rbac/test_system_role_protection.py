"""Test system roles cannot be deleted."""
import pytest
from apps.rbac.models import Role


@pytest.mark.django_db
def test_system_role_deletion_blocked(admin_client, rbac_roles):
    sys_role = Role.objects.get(slug="traffic_operator")
    resp = admin_client.delete(f"/api/roles/{sys_role.id}/")
    assert resp.status_code == 400
    assert Role.objects.filter(id=sys_role.id).exists()
