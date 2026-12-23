"""TrafficPrediction model."""
from django.db import models

from apps.cameras.models import Camera, RoadSegment
from apps.core.models import TimeStampedModel
from apps.vehicle_detection.models import MLModelVersion


class TrafficPrediction(TimeStampedModel):
    """ML-generated short-term traffic condition prediction with uncertainty and evaluation."""

    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name="predictions")
    road_segment = models.ForeignKey(
        RoadSegment, on_delete=models.SET_NULL, null=True, blank=True, related_name="predictions"
    )
    model_version = models.ForeignKey(
        MLModelVersion, on_delete=models.SET_NULL, null=True, blank=True, related_name="predictions"
    )
    horizon_minutes = models.PositiveSmallIntegerField(default=30, db_index=True)
    target_timestamp = models.DateTimeField(db_index=True)
    predicted_density = models.FloatField()
    congestion_probability = models.FloatField()
    expected_condition = models.CharField(max_length=32, default="moderate")
    confidence_lower = models.FloatField(null=True, blank=True)
    confidence_upper = models.FloatField(null=True, blank=True)
    # Populated once actual observation is available for evaluation
    actual_density = models.FloatField(null=True, blank=True)
    absolute_error = models.FloatField(null=True, blank=True)
    features_snapshot = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "tiq_traffic_predictions"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["camera", "horizon_minutes", "target_timestamp"]),
        ]
