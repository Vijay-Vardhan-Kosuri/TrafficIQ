"""Test RBAC permission inheritance from parent roles."""
import pytest
from apps.rbac.models import Role


@pytest.mark.django_db
def test_role_permission_inheritance(rbac_roles):
    auditor_role = Role.objects.get(slug="city_auditor")
    operator_role = Role.objects.get(slug="traffic_operator")
    admin_role = Role.objects.get(slug="traffic_admin")

    auditor_perms = auditor_role.get_all_permission_codes()
    operator_perms = operator_role.get_all_permission_codes()
    admin_perms = admin_role.get_all_permission_codes()

    assert auditor_perms.issubset(operator_perms)
    assert operator_perms.issubset(admin_perms)
    assert "signals.approve" in admin_perms
    assert "signals.approve" not in operator_perms
