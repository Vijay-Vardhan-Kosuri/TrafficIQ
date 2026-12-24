"""Serializers for VideoUpload and VideoProcessingJob."""

from pathlib import Path

from django.conf import settings
from rest_framework import serializers

from apps.video_processing.models import VideoProcessingJob, VideoUpload

ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}


class VideoUploadSerializer(serializers.ModelSerializer):
    camera_name = serializers.CharField(source="camera.name", read_only=True)

    class Meta:
        model = VideoUpload
        fields = [
            "id",
            "camera",
            "camera_name",
            "uploaded_by",
            "title",
            "file",
            "original_filename",
            "file_size_bytes",
            "content_type",
            "duration_seconds",
            "fps",
            "frame_count",
            "resolution",
            "created_at",
        ]
        read_only_fields = [
            "uploaded_by",
            "original_filename",
            "file_size_bytes",
            "content_type",
            "duration_seconds",
            "fps",
            "frame_count",
            "resolution",
        ]

    def validate_file(self, value):
        ext = Path(value.name).suffix.lower()
        if ext not in ALLOWED_VIDEO_EXTENSIONS:
            raise serializers.ValidationError(
                f"Unsupported video format '{ext}'. Allowed formats: {', '.join(sorted(ALLOWED_VIDEO_EXTENSIONS))}."
            )
        max_bytes = getattr(settings, "MAX_VIDEO_UPLOAD_MB", 500) * 1024 * 1024
        if value.size > max_bytes:
            raise serializers.ValidationError(
                f"File exceeds maximum allowed size of {getattr(settings, 'MAX_VIDEO_UPLOAD_MB', 500)} MB."
            )
        return value


class VideoProcessingJobSerializer(serializers.ModelSerializer):
    video_title = serializers.CharField(source="video.title", read_only=True)
    camera_name = serializers.CharField(source="camera.name", read_only=True)

    class Meta:
        model = VideoProcessingJob
        fields = [
            "id",
            "video",
            "video_title",
            "camera",
            "camera_name",
            "created_by",
            "status",
            "progress_pct",
            "frame_sample_rate",
            "confidence_threshold",
            "frames_processed",
            "total_frames",
            "vehicles_detected_count",
            "unique_tracks_count",
            "error_message",
            "processing_logs",
            "started_at",
            "completed_at",
            "created_at",
        ]
