"""CongestionEvent model."""

from django.db import models

from apps.cameras.models import Camera, RoadSegment
from apps.core.models import TimeStampedModel


class CongestionEvent(TimeStampedModel):
    """Detected traffic congestion event with severity, duration, and speed measurability."""

    SEVERITY_NORMAL = "normal"
    SEVERITY_SLOW = "slow"
    SEVERITY_HEAVY = "heavy"
    SEVERITY_SEVERE = "severe"
    SEVERITY_CHOICES = [
        (SEVERITY_NORMAL, "Normal"),
        (SEVERITY_SLOW, "Slow"),
        (SEVERITY_HEAVY, "Heavy"),
        (SEVERITY_SEVERE, "Severe"),
    ]

    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name="congestion_events")
    road_segment = models.ForeignKey(
        RoadSegment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="congestion_events",
    )
    severity = models.CharField(
        max_length=20, choices=SEVERITY_CHOICES, default=SEVERITY_NORMAL, db_index=True
    )
    density_score = models.FloatField()
    vehicle_accumulation = models.PositiveIntegerField(default=0)
    # Only populated when speed can be reliably measured from tracked movement
    avg_speed_kmh = models.FloatField(null=True, blank=True)
    speed_measurable = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)
    started_at = models.DateTimeField(db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField(default=0)
    reason = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "tiq_congestion_events"
        ordering = ["-started_at"]
        indexes = [
            models.Index(fields=["severity", "is_active"]),
            models.Index(fields=["camera", "started_at"]),
        ]
