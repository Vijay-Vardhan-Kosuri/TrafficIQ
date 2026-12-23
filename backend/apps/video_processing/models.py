"""VideoUpload and VideoProcessingJob models."""

from django.conf import settings
from django.db import models

from apps.cameras.models import Camera
from apps.core.models import SoftDeleteModel, TimeStampedModel


class VideoUpload(SoftDeleteModel):
    """Uploaded traffic video file metadata (binary stored on file/object storage)."""

    camera = models.ForeignKey(
        Camera, on_delete=models.SET_NULL, null=True, blank=True, related_name="video_uploads"
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="uploaded_videos",
    )
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="traffic_videos/%Y/%m/%d/")
    original_filename = models.CharField(max_length=255)
    file_size_bytes = models.BigIntegerField(default=0)
    content_type = models.CharField(max_length=100, blank=True)
    duration_seconds = models.FloatField(null=True, blank=True)
    fps = models.FloatField(null=True, blank=True)
    frame_count = models.PositiveIntegerField(null=True, blank=True)
    resolution = models.CharField(max_length=32, blank=True)

    class Meta:
        db_table = "tiq_video_uploads"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.original_filename})"


class VideoProcessingJob(TimeStampedModel):
    """Asynchronous CV/AI video processing job status and metrics."""

    STATUS_PENDING = "pending"
    STATUS_QUEUED = "queued"
    STATUS_PROCESSING = "processing"
    STATUS_COMPLETED = "completed"
    STATUS_FAILED = "failed"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_QUEUED, "Queued"),
        (STATUS_PROCESSING, "Processing"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_FAILED, "Failed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    video = models.ForeignKey(
        VideoUpload, on_delete=models.CASCADE, null=True, blank=True, related_name="jobs"
    )
    camera = models.ForeignKey(
        Camera, on_delete=models.SET_NULL, null=True, blank=True, related_name="processing_jobs"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="processing_jobs",
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True
    )
    progress_pct = models.FloatField(default=0.0)
    frame_sample_rate = models.PositiveSmallIntegerField(default=5)
    confidence_threshold = models.FloatField(default=0.45)
    frames_processed = models.PositiveIntegerField(default=0)
    total_frames = models.PositiveIntegerField(default=0)
    vehicles_detected_count = models.PositiveIntegerField(default=0)
    unique_tracks_count = models.PositiveIntegerField(default=0)
    celery_task_id = models.CharField(max_length=120, blank=True)
    error_message = models.TextField(blank=True)
    processing_logs = models.JSONField(default=list, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "tiq_video_processing_jobs"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "created_at"])]
