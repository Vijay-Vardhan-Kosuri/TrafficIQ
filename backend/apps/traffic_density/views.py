"""Views & serializers for Traffic Density Analytics."""

from django.db.models import Avg
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.models import record_audit_event
from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids
from apps.settings.models import SystemSetting, get_setting_value
from apps.traffic_density.models import TrafficDensityRecord


class TrafficDensitySerializer(serializers.ModelSerializer):
    camera_name = serializers.CharField(source="camera.name", read_only=True)
    camera_code = serializers.CharField(source="camera.camera_code", read_only=True)
    zone_name = serializers.CharField(source="camera.zone.name", read_only=True)

    class Meta:
        model = TrafficDensityRecord
        fields = [
            "id",
            "camera",
            "camera_name",
            "camera_code",
            "zone_name",
            "road_segment",
            "job",
            "vehicle_count",
            "density_score",
            "density_level",
            "lane_densities",
            "interval_start",
            "interval_end",
            "created_at",
        ]


class TrafficDensityViewSet(viewsets.ModelViewSet):
    queryset = TrafficDensityRecord.objects.select_related(
        "camera", "camera__zone", "road_segment"
    ).all()
    serializer_class = TrafficDensitySerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "density.view",
        "retrieve": "density.view",
        "summary": "density.view",
        "thresholds": "density.view",
        "update_thresholds": "density.configure",
        "create": "density.configure",
    }
    filterset_fields = ["camera", "density_level", "camera__zone"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(camera__zone_id__in=allowed)
        return qs

    @action(detail=False, methods=["get"])
    def summary(self, request):
        qs = self.get_queryset()
        avg_density = qs.aggregate(avg=Avg("density_score"))["avg"] or 0.0
        by_camera = list(
            qs.values("camera_id", "camera__camera_code", "camera__name")
            .annotate(avg_density=Avg("density_score"), avg_vehicles=Avg("vehicle_count"))
            .order_by("-avg_density")
        )
        return Response(
            {
                "average_density_score": round(avg_density, 2),
                "total_records": qs.count(),
                "by_camera": by_camera,
                "thresholds": get_setting_value("density.thresholds"),
            }
        )

    @action(detail=False, methods=["get", "put"], url_path="thresholds")
    def thresholds(self, request):
        if request.method == "GET":
            return Response(get_setting_value("density.thresholds"))
        if not request.user.is_superuser:
            from apps.rbac.permissions import user_has_permission

            if not user_has_permission(request.user, "density.configure"):
                return Response({"error": True, "message": "Permission denied."}, status=403)
        obj, _ = SystemSetting.objects.update_or_create(
            key="density.thresholds",
            defaults={
                "category": "density",
                "value": request.data,
                "updated_by": request.user,
            },
        )
        record_audit_event(
            user=request.user,
            action="density.thresholds_updated",
            resource_type="SystemSetting",
            resource_id=obj.id,
            metadata=request.data,
        )
        return Response(obj.value)
