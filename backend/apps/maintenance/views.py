"""Views & serializers for Maintenance Management."""
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.models import record_audit_event
from apps.cameras.models import Camera
from apps.maintenance.models import MaintenanceRequest
from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids


class MaintenanceRequestSerializer(serializers.ModelSerializer):
    camera_code = serializers.CharField(source="camera.camera_code", read_only=True)
    camera_name = serializers.CharField(source="camera.name", read_only=True)
    reported_by_email = serializers.CharField(source="reported_by.email", read_only=True)
    assigned_to_email = serializers.CharField(source="assigned_to.email", read_only=True)

    class Meta:
        model = MaintenanceRequest
        fields = [
            "id",
            "camera",
            "camera_code",
            "camera_name",
            "reported_by",
            "reported_by_email",
            "assigned_to",
            "assigned_to_email",
            "issue_type",
            "priority",
            "status",
            "description",
            "resolution_notes",
            "completed_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["reported_by", "completed_at"]


class MaintenanceRequestViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceRequest.objects.select_related("camera", "reported_by", "assigned_to").all()
    serializer_class = MaintenanceRequestSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "maintenance.view",
        "retrieve": "maintenance.view",
        "create": "maintenance.manage",
        "update": "maintenance.manage",
        "partial_update": "maintenance.manage",
        "destroy": "maintenance.manage",
        "complete": "maintenance.manage",
    }
    filterset_fields = ["status", "priority", "camera"]
    search_fields = ["issue_type", "description", "camera__camera_code"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(camera__zone_id__in=allowed)
        return qs

    def perform_create(self, serializer):
        req = serializer.save(reported_by=self.request.user)
        if req.priority in (MaintenanceRequest.PRIORITY_HIGH, MaintenanceRequest.PRIORITY_URGENT):
            req.camera.status = Camera.STATUS_MAINTENANCE
            req.camera.save(update_fields=["status", "updated_at"])
        record_audit_event(
            user=self.request.user,
            action="maintenance.created",
            resource_type="MaintenanceRequest",
            resource_id=req.id,
        )

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        req = self.get_object()
        req.status = MaintenanceRequest.STATUS_COMPLETED
        req.resolution_notes = request.data.get("resolution_notes", "Maintenance completed")
        req.completed_at = timezone.now()
        req.save(update_fields=["status", "resolution_notes", "completed_at", "updated_at"])
        req.camera.status = Camera.STATUS_ONLINE
        req.camera.save(update_fields=["status", "updated_at"])
        record_audit_event(
            user=request.user,
            action="maintenance.completed",
            resource_type="MaintenanceRequest",
            resource_id=req.id,
        )
        return Response(MaintenanceRequestSerializer(req).data)
