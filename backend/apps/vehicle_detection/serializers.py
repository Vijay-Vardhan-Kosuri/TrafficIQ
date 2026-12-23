"""Serializers for VehicleDetections, VehicleTracks, and MLModelVersions."""

from rest_framework import serializers

from apps.vehicle_detection.models import MLModelVersion, VehicleDetection, VehicleTrack


class MLModelVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModelVersion
        fields = [
            "id",
            "name",
            "version",
            "model_type",
            "framework",
            "metrics",
            "is_active",
            "created_at",
        ]


class VehicleTrackSerializer(serializers.ModelSerializer):
    camera_code = serializers.CharField(source="camera.camera_code", read_only=True)

    class Meta:
        model = VehicleTrack
        fields = [
            "id",
            "job",
            "camera",
            "camera_code",
            "tracker_id",
            "vehicle_class",
            "first_frame",
            "last_frame",
            "avg_confidence",
            "estimated_speed_kmh",
            "lane_number",
            "created_at",
        ]


class VehicleDetectionSerializer(serializers.ModelSerializer):
    camera_code = serializers.CharField(source="camera.camera_code", read_only=True)
    tracker_id = serializers.IntegerField(source="track.tracker_id", read_only=True)

    class Meta:
        model = VehicleDetection
        fields = [
            "id",
            "job",
            "camera",
            "camera_code",
            "track",
            "tracker_id",
            "frame_number",
            "timestamp_sec",
            "vehicle_class",
            "confidence",
            "bbox_x",
            "bbox_y",
            "bbox_w",
            "bbox_h",
            "lane_number",
            "created_at",
        ]
