"""Notification model for role- and zone-scoped operational alerts."""
from django.conf import settings
from django.db import models

from apps.cameras.models import TrafficZone
from apps.core.models import TimeStampedModel


class Notification(TimeStampedModel):
    """Operational notification with severity, zone scope, and read tracking."""

    SEVERITY_INFO = "info"
    SEVERITY_WARNING = "warning"
    SEVERITY_HIGH = "high"
    SEVERITY_CRITICAL = "critical"
    SEVERITY_CHOICES = [
        (SEVERITY_INFO, "Info"),
        (SEVERITY_WARNING, "Warning"),
        (SEVERITY_HIGH, "High"),
        (SEVERITY_CRITICAL, "Critical"),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )
    target_role_slug = models.CharField(max_length=80, blank=True, db_index=True)
    zone = models.ForeignKey(
        TrafficZone, on_delete=models.SET_NULL, null=True, blank=True, related_name="notifications"
    )
    event_type = models.CharField(max_length=60, db_index=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default=SEVERITY_INFO, db_index=True)
    title = models.CharField(max_length=180)
    message = models.TextField()
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "tiq_notifications"
        ordering = ["-created_at"]
