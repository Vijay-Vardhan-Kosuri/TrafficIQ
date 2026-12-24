"""TrafficDensityRecord model."""

from django.db import models

from apps.cameras.models import Camera, RoadSegment
from apps.core.models import TimeStampedModel
from apps.video_processing.models import VideoProcessingJob


class TrafficDensityRecord(TimeStampedModel):
    """Calculated traffic density snapshot for a camera / road segment."""

    LEVEL_LOW = "low"
    LEVEL_MODERATE = "moderate"
    LEVEL_HIGH = "high"
    LEVEL_CRITICAL = "critical"
    DENSITY_LEVELS = [
        (LEVEL_LOW, "Low"),
        (LEVEL_MODERATE, "Moderate"),
        (LEVEL_HIGH, "High"),
        (LEVEL_CRITICAL, "Critical"),
    ]

    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name="density_records")
    road_segment = models.ForeignKey(
        RoadSegment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="density_records",
    )
    job = models.ForeignKey(
        VideoProcessingJob,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="density_records",
    )
    vehicle_count = models.PositiveIntegerField(default=0)
    density_score = models.FloatField(help_text="Normalized traffic density score (0-100)")
    density_level = models.CharField(
        max_length=20, choices=DENSITY_LEVELS, default=LEVEL_LOW, db_index=True
    )
    lane_densities = models.JSONField(default=dict, blank=True)
    interval_start = models.DateTimeField(db_index=True)
    interval_end = models.DateTimeField()

    class Meta:
        db_table = "tiq_traffic_density_records"
        ordering = ["-interval_start"]
        indexes = [
            models.Index(fields=["camera", "interval_start"]),
            models.Index(fields=["density_level", "interval_start"]),
        ]
