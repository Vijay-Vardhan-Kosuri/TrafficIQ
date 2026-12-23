"""RBAC API views for managing roles, permissions, and assignments."""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.models import record_audit_event
from apps.rbac.models import Permission, Role, RolePermission, UserRoleAssignment
from apps.rbac.permissions import HasPermission
from apps.rbac.serializers import (
    PermissionSerializer,
    RoleSerializer,
    UserRoleAssignmentSerializer,
)


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    """List and retrieve granular system permissions."""

    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [HasPermission]
    required_permission = "roles.view"
    search_fields = ["code", "name", "module"]
    filterset_fields = ["module"]


class RoleViewSet(viewsets.ModelViewSet):
    """Manage TrafficIQ operational roles and their permission sets."""

    queryset = Role.objects.prefetch_related("role_permissions__permission").all()
    serializer_class = RoleSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "roles.view",
        "retrieve": "roles.view",
        "create": "roles.manage",
        "update": "roles.manage",
        "partial_update": "roles.manage",
        "destroy": "roles.manage",
        "assign_permissions": "roles.manage",
    }
    search_fields = ["name", "slug", "description"]

    def perform_create(self, serializer):
        role = serializer.save()
        record_audit_event(
            user=self.request.user,
            action="role.created",
            resource_type="Role",
            resource_id=role.id,
            metadata={"name": role.name, "slug": role.slug},
        )

    def perform_update(self, serializer):
        role = serializer.save()
        record_audit_event(
            user=self.request.user,
            action="role.updated",
            resource_type="Role",
            resource_id=role.id,
            metadata={"name": role.name},
        )

    def destroy(self, request, *args, **kwargs):
        role = self.get_object()
        if role.is_system_role:
            return Response(
                {"error": True, "message": "System roles cannot be deleted."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        record_audit_event(
            user=request.user,
            action="role.deleted",
            resource_type="Role",
            resource_id=role.id,
            metadata={"name": role.name},
        )
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"], url_path="permissions")
    def assign_permissions(self, request, pk=None):
        role = self.get_object()
        codes = request.data.get("permission_codes", [])
        perms = Permission.objects.filter(code__in=codes)
        RolePermission.objects.filter(role=role).delete()
        RolePermission.objects.bulk_create(
            [RolePermission(role=role, permission=p) for p in perms],
            ignore_conflicts=True,
        )
        record_audit_event(
            user=request.user,
            action="role.permissions_updated",
            resource_type="Role",
            resource_id=role.id,
            metadata={"permission_codes": list(perms.values_list("code", flat=True))},
        )
        return Response(RoleSerializer(role).data)


class UserRoleAssignmentViewSet(viewsets.ModelViewSet):
    """Assign and revoke roles and zone scopes for users."""

    queryset = UserRoleAssignment.objects.select_related("user", "role").all()
    serializer_class = UserRoleAssignmentSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "users.view",
        "retrieve": "users.view",
        "create": "roles.manage",
        "update": "roles.manage",
        "partial_update": "roles.manage",
        "destroy": "roles.manage",
    }

    def perform_create(self, serializer):
        assignment = serializer.save(assigned_by=self.request.user)
        record_audit_event(
            user=self.request.user,
            action="user.role_assigned",
            resource_type="UserRoleAssignment",
            resource_id=assignment.id,
            metadata={
                "user_id": str(assignment.user_id),
                "role": assignment.role.slug,
                "zone_ids": assignment.zone_ids,
            },
        )
