"""Views for TrafficZones, RoadSegments, Cameras, and Camera Health."""

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.models import record_audit_event
from apps.cameras.models import Camera, CameraHealthLog, RoadSegment, TrafficZone
from apps.cameras.serializers import (
    CameraHealthLogSerializer,
    CameraSerializer,
    RoadSegmentSerializer,
    TrafficZoneSerializer,
)
from apps.notifications.models import Notification
from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids
from apps.traffic_density.models import TrafficDensityRecord
from apps.vehicle_detection.models import VehicleDetection


class TrafficZoneViewSet(viewsets.ModelViewSet):
    queryset = TrafficZone.objects.all()
    serializer_class = TrafficZoneSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "cameras.view",
        "retrieve": "cameras.view",
        "create": "zones.manage",
        "update": "zones.manage",
        "partial_update": "zones.manage",
        "destroy": "zones.manage",
    }
    search_fields = ["name", "code", "city"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(id__in=allowed)
        return qs


class RoadSegmentViewSet(viewsets.ModelViewSet):
    queryset = RoadSegment.objects.select_related("zone").all()
    serializer_class = RoadSegmentSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "cameras.view",
        "retrieve": "cameras.view",
        "create": "zones.manage",
        "update": "zones.manage",
        "partial_update": "zones.manage",
        "destroy": "zones.manage",
    }
    filterset_fields = ["zone"]
    search_fields = ["name", "road_code"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(zone_id__in=allowed)
        return qs


class CameraViewSet(viewsets.ModelViewSet):
    queryset = Camera.objects.select_related("zone", "road_segment").all()
    serializer_class = CameraSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "cameras.view",
        "retrieve": "cameras.view",
        "statistics": "cameras.view",
        "health_logs": "cameras.view",
        "create": "cameras.manage",
        "update": "cameras.manage",
        "partial_update": "cameras.manage",
        "destroy": "cameras.manage",
        "deactivate": "cameras.manage",
        "heartbeat": "cameras.manage",
    }
    filterset_fields = ["zone", "status", "is_active", "stream_type"]
    search_fields = ["name", "camera_code", "location_description"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(zone_id__in=allowed)
        return qs

    def perform_create(self, serializer):
        cam = serializer.save()
        record_audit_event(
            user=self.request.user,
            action="camera.created",
            resource_type="Camera",
            resource_id=cam.id,
            metadata={"camera_code": cam.camera_code, "zone_id": str(cam.zone_id)},
        )

    def perform_update(self, serializer):
        cam = serializer.save()
        record_audit_event(
            user=self.request.user,
            action="camera.updated",
            resource_type="Camera",
            resource_id=cam.id,
            metadata={"camera_code": cam.camera_code, "status": cam.status},
        )

    def perform_destroy(self, instance):
        record_audit_event(
            user=self.request.user,
            action="camera.deleted",
            resource_type="Camera",
            resource_id=instance.id,
            metadata={"camera_code": instance.camera_code},
        )
        instance.delete()

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        camera = self.get_object()
        camera.is_active = False
        camera.status = Camera.STATUS_OFFLINE
        camera.save(update_fields=["is_active", "status", "updated_at"])
        record_audit_event(
            user=request.user,
            action="camera.deactivated",
            resource_type="Camera",
            resource_id=camera.id,
        )
        return Response(CameraSerializer(camera).data)

    @action(detail=True, methods=["post"])
    def heartbeat(self, request, pk=None):
        camera = self.get_object()
        new_status = request.data.get("status", Camera.STATUS_ONLINE)
        latency = request.data.get("latency_ms", 18.0)
        camera.status = new_status
        camera.last_heartbeat = timezone.now()
        camera.save(update_fields=["status", "last_heartbeat", "updated_at"])
        log = CameraHealthLog.objects.create(
            camera=camera,
            status=new_status,
            latency_ms=latency,
            packet_loss_pct=float(request.data.get("packet_loss_pct", 0.0)),
            frame_drop_rate=float(request.data.get("frame_drop_rate", 0.0)),
            notes=request.data.get("notes", ""),
        )
        if new_status == Camera.STATUS_OFFLINE:
            Notification.objects.create(
                target_role_slug="maintenance_engineer",
                zone=camera.zone,
                event_type="camera_offline",
                severity=Notification.SEVERITY_HIGH,
                title=f"Camera {camera.camera_code} Disconnected",
                message=f"Camera {camera.name} at {camera.location_description} went offline.",
            )
        return Response(CameraHealthLogSerializer(log).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"], url_path="health-logs")
    def health_logs(self, request, pk=None):
        camera = self.get_object()
        logs = camera.health_logs.all()[:30]
        return Response({"results": CameraHealthLogSerializer(logs, many=True).data})

    @action(detail=True, methods=["get"])
    def statistics(self, request, pk=None):
        camera = self.get_object()
        total_detections = VehicleDetection.objects.filter(camera=camera).count()
        latest_density = TrafficDensityRecord.objects.filter(camera=camera).first()
        return Response(
            {
                "camera_id": str(camera.id),
                "camera_code": camera.camera_code,
                "status": camera.status,
                "total_detections": total_detections,
                "latest_density_score": latest_density.density_score if latest_density else 0.0,
                "latest_density_level": latest_density.density_level if latest_density else "low",
            }
        )
