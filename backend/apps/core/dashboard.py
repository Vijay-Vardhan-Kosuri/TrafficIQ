"""Centralized Traffic Monitoring Dashboard API aggregating live DB records."""

from django.db.models import Avg
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import AuditLog
from apps.cameras.models import Camera, TrafficZone
from apps.congestion.models import CongestionEvent
from apps.incidents.models import TrafficIncident
from apps.prediction.models import TrafficPrediction
from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids
from apps.signal_optimization.models import SignalRecommendation
from apps.traffic_density.models import TrafficDensityRecord
from apps.vehicle_detection.models import VehicleDetection, VehicleTrack


class DashboardOverviewView(APIView):
    """Aggregate real-time traffic monitoring metrics from PostgreSQL/MySQL/SQLite."""

    permission_classes = [HasPermission]
    required_permission = "dashboard.view"

    def get(self, request):
        allowed = get_user_allowed_zone_ids(request.user)

        cameras_qs = Camera.objects.select_related("zone").all()
        density_qs = TrafficDensityRecord.objects.select_related("camera").all()
        congestion_qs = CongestionEvent.objects.select_related("camera").all()
        incidents_qs = TrafficIncident.objects.select_related("zone").all()
        predictions_qs = TrafficPrediction.objects.select_related("camera").all()
        signals_qs = SignalRecommendation.objects.select_related("signal_config").all()
        tracks_qs = VehicleTrack.objects.all()
        detections_qs = VehicleDetection.objects.all()

        if allowed is not None:
            cameras_qs = cameras_qs.filter(zone_id__in=allowed)
            density_qs = density_qs.filter(camera__zone_id__in=allowed)
            congestion_qs = congestion_qs.filter(camera__zone_id__in=allowed)
            incidents_qs = incidents_qs.filter(zone_id__in=allowed)
            predictions_qs = predictions_qs.filter(camera__zone_id__in=allowed)
            signals_qs = signals_qs.filter(signal_config__zone_id__in=allowed)
            tracks_qs = tracks_qs.filter(camera__zone_id__in=allowed)
            detections_qs = detections_qs.filter(camera__zone_id__in=allowed)

        total_cameras = cameras_qs.count()
        active_cameras = cameras_qs.filter(status=Camera.STATUS_ONLINE, is_active=True).count()
        inactive_cameras = total_cameras - active_cameras

        avg_density = density_qs.aggregate(avg=Avg("density_score"))["avg"] or 0.0
        active_congestion = congestion_qs.filter(is_active=True)
        congested_cameras = active_congestion.values("camera_id").distinct().count()
        normal_cameras = max(0, total_cameras - congested_cameras)
        critical_locations = list(
            active_congestion.filter(severity__in=["heavy", "severe"]).values(
                "camera__id", "camera__camera_code", "camera__name", "severity", "density_score"
            )[:6]
        )

        measurable_speeds = congestion_qs.filter(speed_measurable=True, avg_speed_kmh__isnull=False)
        avg_speed = measurable_speeds.aggregate(avg=Avg("avg_speed_kmh"))["avg"]

        recent_density = list(
            density_qs.order_by("-interval_start")[:12].values(
                "camera__camera_code",
                "density_score",
                "density_level",
                "vehicle_count",
                "interval_start",
            )
        )
        recent_activity = list(
            AuditLog.objects.order_by("-created_at")[:8].values(
                "id", "user_email", "action", "resource_type", "status", "created_at"
            )
        )

        return Response(
            {
                "kpis": {
                    "total_cameras": total_cameras,
                    "active_cameras": active_cameras,
                    "inactive_cameras": inactive_cameras,
                    "total_detected_vehicles": tracks_qs.count() or detections_qs.count(),
                    "current_avg_density": round(avg_density, 2),
                    "congested_roads": congested_cameras,
                    "normal_roads": normal_cameras,
                    "open_incidents": incidents_qs.filter(
                        status__in=["open", "investigating"]
                    ).count(),
                    "pending_signal_recommendations": signals_qs.filter(status="pending").count(),
                    "average_vehicle_speed_kmh": round(avg_speed, 1)
                    if avg_speed is not None
                    else None,
                    "total_zones": TrafficZone.objects.filter(is_active=True).count(),
                },
                "critical_locations": critical_locations,
                "recent_density": recent_density,
                "latest_predictions": list(
                    predictions_qs.order_by("-created_at")[:5].values(
                        "id",
                        "camera__camera_code",
                        "horizon_minutes",
                        "predicted_density",
                        "congestion_probability",
                        "expected_condition",
                    )
                ),
                "pending_recommendations": list(
                    signals_qs.filter(status="pending")
                    .order_by("-created_at")[:5]
                    .values(
                        "id",
                        "signal_config__intersection_name",
                        "congestion_severity",
                        "expected_benefit",
                        "created_at",
                    )
                ),
                "recent_activity": recent_activity,
            }
        )
