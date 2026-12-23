"""TrafficIncident model."""
from django.conf import settings
from django.db import models

from apps.cameras.models import Camera, RoadSegment, TrafficZone
from apps.core.models import SoftDeleteModel


class TrafficIncident(SoftDeleteModel):
    """Operational traffic incident reported by operators or triggered by severe events."""

    SEVERITY_LOW = "low"
    SEVERITY_MEDIUM = "medium"
    SEVERITY_HIGH = "high"
    SEVERITY_CRITICAL = "critical"
    SEVERITY_CHOICES = [
        (SEVERITY_LOW, "Low"),
        (SEVERITY_MEDIUM, "Medium"),
        (SEVERITY_HIGH, "High"),
        (SEVERITY_CRITICAL, "Critical"),
    ]

    STATUS_OPEN = "open"
    STATUS_INVESTIGATING = "investigating"
    STATUS_RESOLVED = "resolved"
    STATUS_CLOSED = "closed"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Open"),
        (STATUS_INVESTIGATING, "Investigating"),
        (STATUS_RESOLVED, "Resolved"),
        (STATUS_CLOSED, "Closed"),
    ]

    title = models.CharField(max_length=180)
    incident_type = models.CharField(max_length=60, default="congestion")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default=STATUS_OPEN, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_OPEN, db_index=True)
    zone = models.ForeignKey(TrafficZone, on_delete=models.PROTECT, related_name="incidents")
    road_segment = models.ForeignKey(
        RoadSegment, on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents"
    )
    camera = models.ForeignKey(
        Camera, on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents"
    )
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="reported_incidents"
    )
    description = models.TextField()
    resolution_notes = models.TextField(blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "tiq_traffic_incidents"
        ordering = ["-created_at"]
