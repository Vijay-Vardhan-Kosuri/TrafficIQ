"""Views & serializers for Congestion Detection & Monitoring."""

from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.models import record_audit_event
from apps.congestion.models import CongestionEvent
from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids


class CongestionEventSerializer(serializers.ModelSerializer):
    camera_name = serializers.CharField(source="camera.name", read_only=True)
    camera_code = serializers.CharField(source="camera.camera_code", read_only=True)
    zone_name = serializers.CharField(source="camera.zone.name", read_only=True)

    class Meta:
        model = CongestionEvent
        fields = [
            "id",
            "camera",
            "camera_name",
            "camera_code",
            "zone_name",
            "road_segment",
            "severity",
            "density_score",
            "vehicle_accumulation",
            "avg_speed_kmh",
            "speed_measurable",
            "is_active",
            "started_at",
            "resolved_at",
            "duration_seconds",
            "reason",
            "created_at",
        ]


class CongestionEventViewSet(viewsets.ModelViewSet):
    queryset = CongestionEvent.objects.select_related(
        "camera", "camera__zone", "road_segment"
    ).all()
    serializer_class = CongestionEventSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "congestion.view",
        "retrieve": "congestion.view",
        "resolve": "incidents.manage",
        "create": "incidents.manage",
    }
    filterset_fields = ["camera", "severity", "is_active", "camera__zone"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(camera__zone_id__in=allowed)
        return qs

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        event = self.get_object()
        now = timezone.now()
        event.is_active = False
        event.resolved_at = now
        event.duration_seconds = max(0, int((now - event.started_at).total_seconds()))
        event.save(update_fields=["is_active", "resolved_at", "duration_seconds", "updated_at"])
        record_audit_event(
            user=request.user,
            action="congestion.resolved",
            resource_type="CongestionEvent",
            resource_id=event.id,
        )
        return Response(CongestionEventSerializer(event).data)
