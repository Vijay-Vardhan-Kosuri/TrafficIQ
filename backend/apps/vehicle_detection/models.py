"""MLModelVersion, VehicleTrack, and VehicleDetection models."""

from django.db import models

from apps.cameras.models import Camera
from apps.core.models import TimeStampedModel
from apps.video_processing.models import VideoProcessingJob


class MLModelVersion(TimeStampedModel):
    """Registry of CV detection and ML prediction model versions."""

    TYPE_DETECTION = "detection"
    TYPE_PREDICTION = "prediction"
    MODEL_TYPE_CHOICES = [
        (TYPE_DETECTION, "Object Detection (CV)"),
        (TYPE_PREDICTION, "Traffic Prediction (ML)"),
    ]

    name = models.CharField(max_length=120)
    version = models.CharField(max_length=40)
    model_type = models.CharField(max_length=20, choices=MODEL_TYPE_CHOICES, db_index=True)
    framework = models.CharField(max_length=60, default="OpenCV+YOLO")
    artifact_path = models.CharField(max_length=255, blank=True)
    metrics = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "tiq_ml_model_versions"
        unique_together = ("name", "version")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} v{self.version}"


class VehicleTrack(TimeStampedModel):
    """Unique tracked vehicle identity across consecutive video frames."""

    VEHICLE_CLASSES = [
        ("car", "Car"),
        ("motorcycle", "Motorcycle"),
        ("bus", "Bus"),
        ("truck", "Truck"),
        ("bicycle", "Bicycle"),
        ("other", "Other"),
    ]

    job = models.ForeignKey(VideoProcessingJob, on_delete=models.CASCADE, related_name="tracks")
    camera = models.ForeignKey(
        Camera, on_delete=models.SET_NULL, null=True, blank=True, related_name="vehicle_tracks"
    )
    tracker_id = models.PositiveIntegerField(db_index=True)
    vehicle_class = models.CharField(
        max_length=20, choices=VEHICLE_CLASSES, default="car", db_index=True
    )
    first_frame = models.PositiveIntegerField(default=0)
    last_frame = models.PositiveIntegerField(default=0)
    avg_confidence = models.FloatField(default=0.0)
    estimated_speed_kmh = models.FloatField(null=True, blank=True)
    lane_number = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        db_table = "tiq_vehicle_tracks"
        unique_together = ("job", "tracker_id")
        ordering = ["first_frame"]


class VehicleDetection(TimeStampedModel):
    """Individual frame-level vehicle detection bounding box & classification."""

    job = models.ForeignKey(VideoProcessingJob, on_delete=models.CASCADE, related_name="detections")
    camera = models.ForeignKey(
        Camera, on_delete=models.SET_NULL, null=True, blank=True, related_name="detections"
    )
    track = models.ForeignKey(
        VehicleTrack, on_delete=models.SET_NULL, null=True, blank=True, related_name="detections"
    )
    model_version = models.ForeignKey(
        MLModelVersion, on_delete=models.SET_NULL, null=True, blank=True, related_name="detections"
    )
    frame_number = models.PositiveIntegerField(db_index=True)
    timestamp_sec = models.FloatField(default=0.0)
    vehicle_class = models.CharField(
        max_length=20, choices=VehicleTrack.VEHICLE_CLASSES, db_index=True
    )
    confidence = models.FloatField()
    bbox_x = models.FloatField()
    bbox_y = models.FloatField()
    bbox_w = models.FloatField()
    bbox_h = models.FloatField()
    lane_number = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        db_table = "tiq_vehicle_detections"
        ordering = ["frame_number", "-confidence"]
        indexes = [
            models.Index(fields=["camera", "created_at"]),
            models.Index(fields=["vehicle_class", "created_at"]),
        ]
