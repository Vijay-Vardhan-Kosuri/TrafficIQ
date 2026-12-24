"""Configurable system settings for TrafficIQ thresholds and policies."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class SystemSetting(TimeStampedModel):
    """Key-value configuration store for operational thresholds and policies."""

    CATEGORY_CHOICES = [
        ("general", "General"),
        ("density", "Traffic Density Thresholds"),
        ("congestion", "Congestion Thresholds"),
        ("detection", "Vehicle Detection"),
        ("prediction", "Prediction Settings"),
        ("signals", "Signal Timing Constraints"),
        ("notifications", "Notification Preferences"),
        ("retention", "Data Retention Policies"),
    ]

    key = models.CharField(max_length=120, unique=True, db_index=True)
    value = models.JSONField(default=dict)
    category = models.CharField(
        max_length=40, choices=CATEGORY_CHOICES, default="general", db_index=True
    )
    description = models.TextField(blank=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_settings",
    )

    class Meta:
        db_table = "tiq_system_settings"
        ordering = ["category", "key"]

    def __str__(self):
        return f"{self.key} ({self.category})"


DEFAULT_SYSTEM_SETTINGS = {
    "density.thresholds": {
        "category": "density",
        "value": {"low_max": 15, "moderate_max": 35, "high_max": 60},
        "description": "Density score thresholds (0-100 scale) for Low, Moderate, High, and Critical.",
    },
    "congestion.thresholds": {
        "category": "congestion",
        "value": {
            "slow_density": 35,
            "heavy_density": 60,
            "severe_density": 80,
            "slow_speed_kmh": 28,
            "heavy_speed_kmh": 15,
        },
        "description": "Congestion classification thresholds based on density and speed.",
    },
    "detection.confidence_threshold": {
        "category": "detection",
        "value": {"min_confidence": 0.45, "frame_sample_rate": 5},
        "description": "Minimum YOLO/CV detection confidence and frame sampling interval.",
    },
    "prediction.horizons": {
        "category": "prediction",
        "value": {"supported_horizons": [15, 30, 60], "default_horizon": 30},
        "description": "Supported prediction horizons in minutes.",
    },
    "signals.constraints": {
        "category": "signals",
        "value": {
            "min_green_sec": 15,
            "max_green_sec": 90,
            "min_red_sec": 15,
            "max_red_sec": 120,
            "require_human_approval": True,
        },
        "description": "Safety constraints for signal timing recommendations.",
    },
    "retention.policy": {
        "category": "retention",
        "value": {"detection_days": 90, "video_days": 30, "audit_days": 365},
        "description": "Data retention periods in days.",
    },
}


def get_setting_value(key: str, default=None):
    """Fetch a setting value from DB with fallback to defaults."""
    try:
        obj = SystemSetting.objects.filter(key=key).first()
        if obj is not None:
            return obj.value
    except Exception:
        pass
    if key in DEFAULT_SYSTEM_SETTINGS:
        return DEFAULT_SYSTEM_SETTINGS[key]["value"]
    return default
