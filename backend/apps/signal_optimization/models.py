"""SignalConfiguration, SignalRecommendation, and SignalApprovalHistory models."""
from django.conf import settings
from django.db import models

from apps.cameras.models import Camera, RoadSegment, TrafficZone
from apps.core.models import TimeStampedModel


class SignalConfiguration(TimeStampedModel):
    """Current traffic signal timing configuration at an intersection/zone."""

    zone = models.ForeignKey(TrafficZone, on_delete=models.CASCADE, related_name="signal_configs")
    road_segment = models.ForeignKey(
        RoadSegment, on_delete=models.SET_NULL, null=True, blank=True, related_name="signal_configs"
    )
    camera = models.ForeignKey(
        Camera, on_delete=models.SET_NULL, null=True, blank=True, related_name="signal_configs"
    )
    intersection_name = models.CharField(max_length=150)
    controller_id = models.CharField(max_length=64, unique=True)
    green_duration_sec = models.PositiveSmallIntegerField(default=40)
    yellow_duration_sec = models.PositiveSmallIntegerField(default=4)
    red_duration_sec = models.PositiveSmallIntegerField(default=45)
    cycle_length_sec = models.PositiveSmallIntegerField(default=89)
    priority_lane = models.CharField(max_length=64, default="Lane 1 (Main)")
    simulation_mode = models.BooleanField(default=True)
    last_updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = "tiq_signal_configurations"
        ordering = ["intersection_name"]

    def __str__(self):
        return f"{self.controller_id} - {self.intersection_name}"


class SignalRecommendation(TimeStampedModel):
    """AI-generated traffic signal optimization recommendation requiring human approval."""

    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_SIMULATED = "simulated"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending Review"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
        (STATUS_SIMULATED, "Simulated"),
    ]

    signal_config = models.ForeignKey(
        SignalConfiguration, on_delete=models.CASCADE, related_name="recommendations"
    )
    current_config = models.JSONField(default=dict)
    recommended_config = models.JSONField(default=dict)
    reason = models.TextField()
    expected_benefit = models.CharField(max_length=255)
    congestion_severity = models.CharField(max_length=20, default="moderate")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    simulation_result = models.JSONField(default=dict, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_signal_recommendations",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)

    class Meta:
        db_table = "tiq_signal_recommendations"
        ordering = ["-created_at"]


class SignalApprovalHistory(TimeStampedModel):
    """Immutable log of signal recommendation review decisions and outcomes."""

    recommendation = models.ForeignKey(
        SignalRecommendation, on_delete=models.CASCADE, related_name="approval_history"
    )
    action = models.CharField(max_length=32)  # approved, rejected, simulated
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)
    previous_config = models.JSONField(default=dict)
    applied_config = models.JSONField(default=dict)
    observed_outcome = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "tiq_signal_approval_history"
        ordering = ["-created_at"]
