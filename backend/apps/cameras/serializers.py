"""Serializers for TrafficZones, RoadSegments, Cameras, and Health Logs."""

import hashlib

from rest_framework import serializers

from apps.cameras.models import Camera, CameraHealthLog, RoadSegment, TrafficZone


class TrafficZoneSerializer(serializers.ModelSerializer):
    cameras_count = serializers.IntegerField(source="cameras.count", read_only=True)

    class Meta:
        model = TrafficZone
        fields = [
            "id",
            "name",
            "code",
            "city",
            "description",
            "center_lat",
            "center_lng",
            "is_active",
            "cameras_count",
            "created_at",
        ]


class RoadSegmentSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)

    class Meta:
        model = RoadSegment
        fields = [
            "id",
            "zone",
            "zone_name",
            "name",
            "road_code",
            "lanes_count",
            "speed_limit_kmh",
            "length_meters",
            "start_lat",
            "start_lng",
            "end_lat",
            "end_lng",
            "created_at",
        ]


class CameraHealthLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = CameraHealthLog
        fields = [
            "id",
            "camera",
            "status",
            "latency_ms",
            "packet_loss_pct",
            "frame_drop_rate",
            "notes",
            "created_at",
        ]


class CameraSerializer(serializers.ModelSerializer):
    """Camera serializer that strictly masks stream credentials."""

    zone_name = serializers.CharField(source="zone.name", read_only=True)
    road_segment_name = serializers.CharField(source="road_segment.name", read_only=True)
    masked_stream_url = serializers.ReadOnlyField()
    stream_password = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Camera
        fields = [
            "id",
            "name",
            "camera_code",
            "zone",
            "zone_name",
            "road_segment",
            "road_segment_name",
            "location_description",
            "latitude",
            "longitude",
            "ip_address",
            "stream_type",
            "stream_url",
            "stream_username",
            "stream_password",
            "masked_stream_url",
            "status",
            "is_active",
            "fps",
            "resolution",
            "lane_config",
            "last_heartbeat",
            "created_at",
        ]
        extra_kwargs = {
            "stream_url": {"write_only": True, "required": False},
            "stream_username": {"write_only": True, "required": False},
        }

    def validate(self, attrs):
        stream_type = attrs.get(
            "stream_type", getattr(self.instance, "stream_type", Camera.STREAM_RTSP)
        )
        stream_url = attrs.get("stream_url", getattr(self.instance, "stream_url", ""))
        if stream_type == Camera.STREAM_RTSP and stream_url:
            if not (
                stream_url.startswith("rtsp://")
                or stream_url.startswith("rtsps://")
                or stream_url.startswith("http")
            ):
                raise serializers.ValidationError(
                    {
                        "stream_url": "RTSP camera stream_url must start with rtsp://, rtsps://, or http(s)://."
                    }
                )
        return attrs

    def create(self, validated_data):
        raw_pw = validated_data.pop("stream_password", "")
        if raw_pw:
            validated_data["stream_password_encrypted"] = hashlib.sha256(
                raw_pw.encode()
            ).hexdigest()
        return super().create(validated_data)

    def update(self, instance, validated_data):
        raw_pw = validated_data.pop("stream_password", None)
        if raw_pw:
            validated_data["stream_password_encrypted"] = hashlib.sha256(
                raw_pw.encode()
            ).hexdigest()
        return super().update(instance, validated_data)
