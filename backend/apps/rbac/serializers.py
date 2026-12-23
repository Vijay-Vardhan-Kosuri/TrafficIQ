"""Serializers for RBAC roles, permissions, and user role assignments."""

from rest_framework import serializers

from apps.rbac.models import Permission, Role, RolePermission, UserRoleAssignment


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description", "created_at"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()
    effective_permissions = serializers.SerializerMethodField()
    permission_ids = serializers.ListField(
        child=serializers.UUIDField(), write_only=True, required=False
    )
    parent_role_name = serializers.CharField(source="parent_role.name", read_only=True)

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "is_system_role",
            "parent_role",
            "parent_role_name",
            "permissions",
            "effective_permissions",
            "permission_ids",
            "created_at",
        ]
        read_only_fields = ["is_system_role"]

    def get_permissions(self, obj):
        perms = Permission.objects.filter(permission_roles__role=obj).order_by("module", "code")
        return PermissionSerializer(perms, many=True).data

    def get_effective_permissions(self, obj):
        return sorted(obj.get_all_permission_codes())

    def create(self, validated_data):
        perm_ids = validated_data.pop("permission_ids", [])
        role = super().create(validated_data)
        if perm_ids:
            perms = Permission.objects.filter(id__in=perm_ids)
            RolePermission.objects.bulk_create(
                [RolePermission(role=role, permission=p) for p in perms],
                ignore_conflicts=True,
            )
        return role

    def update(self, instance, validated_data):
        perm_ids = validated_data.pop("permission_ids", None)
        role = super().update(instance, validated_data)
        if perm_ids is not None:
            RolePermission.objects.filter(role=role).delete()
            perms = Permission.objects.filter(id__in=perm_ids)
            RolePermission.objects.bulk_create(
                [RolePermission(role=role, permission=p) for p in perms],
                ignore_conflicts=True,
            )
        return role


class UserRoleAssignmentSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source="role.name", read_only=True)
    role_slug = serializers.CharField(source="role.slug", read_only=True)

    class Meta:
        model = UserRoleAssignment
        fields = [
            "id",
            "user",
            "role",
            "role_name",
            "role_slug",
            "zone_ids",
            "assigned_by",
            "created_at",
        ]
        read_only_fields = ["assigned_by"]
