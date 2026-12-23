"""Views for Vehicle Detection results, tracks, statistics, and model versions."""

from django.db.models import Avg, Count
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids
from apps.vehicle_detection.models import MLModelVersion, VehicleDetection, VehicleTrack
from apps.vehicle_detection.serializers import (
    MLModelVersionSerializer,
    VehicleDetectionSerializer,
    VehicleTrackSerializer,
)


class VehicleDetectionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = VehicleDetection.objects.select_related("camera", "track").all()
    serializer_class = VehicleDetectionSerializer
    permission_classes = [HasPermission]
    required_permission = "detections.view"
    filterset_fields = ["camera", "job", "vehicle_class", "lane_number"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(camera__zone_id__in=allowed)
        return qs

    @action(detail=False, methods=["get"])
    def statistics(self, request):
        qs = self.get_queryset()
        camera_id = request.query_params.get("camera")
        if camera_id:
            qs = qs.filter(camera_id=camera_id)

        by_class = list(
            qs.values("vehicle_class")
            .annotate(count=Count("id"), avg_confidence=Avg("confidence"))
            .order_by("-count")
        )
        track_qs = VehicleTrack.objects.all()
        if camera_id:
            track_qs = track_qs.filter(camera_id=camera_id)
        unique_vehicles = track_qs.count()
        unique_by_class = list(
            track_qs.values("vehicle_class").annotate(count=Count("id")).order_by("-count")
        )
        return Response(
            {
                "total_frame_detections": qs.count(),
                "unique_tracked_vehicles": unique_vehicles,
                "by_class": by_class,
                "unique_by_class": unique_by_class,
            }
        )


class VehicleTrackViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = VehicleTrack.objects.select_related("camera").all()
    serializer_class = VehicleTrackSerializer
    permission_classes = [HasPermission]
    required_permission = "detections.view"
    filterset_fields = ["camera", "job", "vehicle_class"]


class MLModelVersionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MLModelVersion.objects.all()
    serializer_class = MLModelVersionSerializer
    permission_classes = [HasPermission]
    required_permission = "detections.view"
    filterset_fields = ["model_type", "is_active"]
