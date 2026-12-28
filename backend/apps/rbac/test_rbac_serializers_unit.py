"""Unit tests for RBAC serializers."""
from apps.rbac.serializers import PermissionSerializer, RoleSerializer, UserRoleAssignmentSerializer


def test_rbac_serializers_fields():
    assert "code" in PermissionSerializer.Meta.fields
    assert "name" in RoleSerializer.Meta.fields
    assert "role" in UserRoleAssignmentSerializer.Meta.fields
