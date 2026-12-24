"""Read-only Audit Log API views."""

from rest_framework import serializers, viewsets

from apps.audit.models import AuditLog
from apps.rbac.permissions import HasPermission


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id",
            "user",
            "user_email",
            "action",
            "resource_type",
            "resource_id",
            "status",
            "ip_address",
            "user_agent",
            "metadata",
            "created_at",
        ]


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Immutable audit log viewer (no create/update/delete endpoints exposed)."""

    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [HasPermission]
    required_permission = "audit.view"
    filterset_fields = ["action", "resource_type", "status"]
    search_fields = ["user_email", "action", "resource_type", "resource_id"]
