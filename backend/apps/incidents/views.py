"""Views & serializers for Traffic Incident Management."""
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.models import record_audit_event
from apps.incidents.models import TrafficIncident
from apps.notifications.models import Notification
from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids


class TrafficIncidentSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    camera_code = serializers.CharField(source="camera.camera_code", read_only=True)
    reported_by_email = serializers.CharField(source="reported_by.email", read_only=True)

    class Meta:
        model = TrafficIncident
        fields = [
            "id",
            "title",
            "incident_type",
            "severity",
            "status",
            "zone",
            "zone_name",
            "road_segment",
            "camera",
            "camera_code",
            "reported_by",
            "reported_by_email",
            "description",
            "resolution_notes",
            "resolved_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["reported_by", "resolved_at"]


class TrafficIncidentViewSet(viewsets.ModelViewSet):
    queryset = TrafficIncident.objects.select_related("zone", "camera", "reported_by").all()
    serializer_class = TrafficIncidentSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "incidents.view",
        "retrieve": "incidents.view",
        "create": "incidents.manage",
        "update": "incidents.manage",
        "partial_update": "incidents.manage",
        "destroy": "incidents.manage",
        "resolve": "incidents.manage",
    }
    filterset_fields = ["severity", "status", "zone", "camera"]
    search_fields = ["title", "description", "incident_type"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(zone_id__in=allowed)
        return qs

    def perform_create(self, serializer):
        incident = serializer.save(reported_by=self.request.user)
        Notification.objects.create(
            target_role_slug="traffic_admin",
            zone=incident.zone,
            event_type="incident_reported",
            severity=Notification.SEVERITY_HIGH if incident.severity in ("high", "critical") else Notification.SEVERITY_WARNING,
            title=f"Incident Reported: {incident.title}",
            message=incident.description[:250],
        )
        record_audit_event(
            user=self.request.user,
            action="incident.created",
            resource_type="TrafficIncident",
            resource_id=incident.id,
        )

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        incident = self.get_object()
        incident.status = TrafficIncident.STATUS_RESOLVED
        incident.resolution_notes = request.data.get("resolution_notes", "Resolved by operator")
        incident.resolved_at = timezone.now()
        incident.save(update_fields=["status", "resolution_notes", "resolved_at", "updated_at"])
        record_audit_event(
            user=request.user,
            action="incident.resolved",
            resource_type="TrafficIncident",
            resource_id=incident.id,
        )
        return Response(TrafficIncidentSerializer(incident).data)
