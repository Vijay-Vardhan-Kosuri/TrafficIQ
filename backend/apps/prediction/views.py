"""Views & serializers for ML Traffic Condition Prediction."""
from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from ai_engine.prediction.predictor import TrafficPredictor
from apps.audit.models import record_audit_event
from apps.cameras.models import Camera
from apps.prediction.models import TrafficPrediction
from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids
from apps.traffic_density.models import TrafficDensityRecord
from apps.vehicle_detection.models import MLModelVersion


class TrafficPredictionSerializer(serializers.ModelSerializer):
    camera_name = serializers.CharField(source="camera.name", read_only=True)
    camera_code = serializers.CharField(source="camera.camera_code", read_only=True)
    model_name = serializers.CharField(source="model_version.name", read_only=True)

    class Meta:
        model = TrafficPrediction
        fields = [
            "id",
            "camera",
            "camera_name",
            "camera_code",
            "road_segment",
            "model_version",
            "model_name",
            "horizon_minutes",
            "target_timestamp",
            "predicted_density",
            "congestion_probability",
            "expected_condition",
            "confidence_lower",
            "confidence_upper",
            "actual_density",
            "absolute_error",
            "features_snapshot",
            "created_at",
        ]


class TrafficPredictionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TrafficPrediction.objects.select_related("camera", "model_version").all()
    serializer_class = TrafficPredictionSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "predictions.view",
        "retrieve": "predictions.view",
        "evaluate": "predictions.view",
        "generate": "predictions.run",
    }
    filterset_fields = ["camera", "horizon_minutes", "expected_condition"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(camera__zone_id__in=allowed)
        return qs

    @action(detail=False, methods=["post"])
    def generate(self, request):
        camera_id = request.data.get("camera_id")
        horizon = int(request.data.get("horizon_minutes", 30))
        if horizon not in (15, 30, 60):
            return Response(
                {"error": True, "message": "Supported prediction horizons are 15, 30, and 60 minutes."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        camera = Camera.objects.filter(id=camera_id).first()
        if not camera:
            return Response({"error": True, "message": "Camera not found."}, status=status.HTTP_404_NOT_FOUND)

        recent_density = list(TrafficDensityRecord.objects.filter(camera=camera).order_by("-interval_start")[:10])
        current_density = recent_density[0].density_score if recent_density else 28.0
        vehicle_count = recent_density[0].vehicle_count if recent_density else 10
        rolling_mean = (
            sum(r.density_score for r in recent_density) / len(recent_density)
            if recent_density
            else current_density
        )

        predictor = TrafficPredictor()
        metrics = predictor.train()
        now = timezone.now()
        out = predictor.predict(
            timestamp=now,
            current_density=current_density,
            rolling_mean_density=rolling_mean,
            vehicle_count=vehicle_count,
            horizon_minutes=horizon,
        )
        model_ver, _ = MLModelVersion.objects.update_or_create(
            name="TrafficIQ-RandomForest",
            version="1.0.0",
            defaults={
                "model_type": MLModelVersion.TYPE_PREDICTION,
                "framework": "scikit-learn",
                "metrics": {"mae": metrics.mae, "rmse": metrics.rmse, "r2": metrics.r2, "samples": metrics.sample_count},
            },
        )
        pred = TrafficPrediction.objects.create(
            camera=camera,
            road_segment=camera.road_segment,
            model_version=model_ver,
            horizon_minutes=horizon,
            target_timestamp=now + timedelta(minutes=horizon),
            predicted_density=out.predicted_density,
            congestion_probability=out.congestion_probability,
            expected_condition=out.expected_condition,
            confidence_lower=out.confidence_lower,
            confidence_upper=out.confidence_upper,
            features_snapshot=out.features,
        )
        record_audit_event(
            user=request.user,
            action="prediction.generated",
            resource_type="TrafficPrediction",
            resource_id=pred.id,
            metadata={"camera_id": str(camera.id), "horizon_minutes": horizon},
        )
        return Response(TrafficPredictionSerializer(pred).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"])
    def evaluate(self, request):
        predictor = TrafficPredictor()
        metrics = predictor.train()
        evaluated_records = self.get_queryset().exclude(actual_density__isnull=True)[:25]
        return Response(
            {
                "model": "TrafficIQ-RandomForest v1.0.0",
                "validation_metrics": {
                    "mae": metrics.mae,
                    "rmse": metrics.rmse,
                    "r2": metrics.r2,
                    "test_sample_count": metrics.sample_count,
                },
                "actual_vs_predicted": TrafficPredictionSerializer(evaluated_records, many=True).data,
            }
        )
