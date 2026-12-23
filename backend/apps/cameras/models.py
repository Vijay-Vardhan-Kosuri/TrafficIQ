"""TrafficZone, RoadSegment, Camera, and CameraHealthLog models."""

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.core.models import SoftDeleteModel, TimeStampedModel


class TrafficZone(SoftDeleteModel):
    """Geographic traffic control zone."""

    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=32, unique=True, db_index=True)
    city = models.CharField(max_length=100, default="Metro City")
    description = models.TextField(blank=True)
    center_lat = models.FloatField(validators=[MinValueValidator(-90.0), MaxValueValidator(90.0)])
    center_lng = models.FloatField(validators=[MinValueValidator(-180.0), MaxValueValidator(180.0)])
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "tiq_traffic_zones"
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class RoadSegment(SoftDeleteModel):
    """Monitored road segment or intersection within a TrafficZone."""

    zone = models.ForeignKey(TrafficZone, on_delete=models.CASCADE, related_name="road_segments")
    name = models.CharField(max_length=180)
    road_code = models.CharField(max_length=40, unique=True, db_index=True)
    lanes_count = models.PositiveSmallIntegerField(
        default=2, validators=[MinValueValidator(1), MaxValueValidator(16)]
    )
    speed_limit_kmh = models.PositiveSmallIntegerField(
        default=50, validators=[MinValueValidator(10), MaxValueValidator(160)]
    )
    length_meters = models.PositiveIntegerField(default=500)
    start_lat = models.FloatField(validators=[MinValueValidator(-90.0), MaxValueValidator(90.0)])
    start_lng = models.FloatField(validators=[MinValueValidator(-180.0), MaxValueValidator(180.0)])
    end_lat = models.FloatField(validators=[MinValueValidator(-90.0), MaxValueValidator(90.0)])
    end_lng = models.FloatField(validators=[MinValueValidator(-180.0), MaxValueValidator(180.0)])

    class Meta:
        db_table = "tiq_road_segments"
        ordering = ["zone", "name"]

    def __str__(self):
        return f"{self.road_code} ({self.name})"


class Camera(SoftDeleteModel):
    """CCTV camera configuration and operational status."""

    STREAM_RTSP = "rtsp"
    STREAM_UPLOAD = "upload"
    STREAM_WEBCAM = "webcam"
    STREAM_TYPE_CHOICES = [
        (STREAM_RTSP, "RTSP Stream"),
        (STREAM_UPLOAD, "Uploaded Video"),
        (STREAM_WEBCAM, "Development Webcam"),
    ]

    STATUS_ONLINE = "online"
    STATUS_OFFLINE = "offline"
    STATUS_MAINTENANCE = "maintenance"
    STATUS_DEGRADED = "degraded"
    STATUS_CHOICES = [
        (STATUS_ONLINE, "Online"),
        (STATUS_OFFLINE, "Offline"),
        (STATUS_MAINTENANCE, "Maintenance"),
        (STATUS_DEGRADED, "Degraded"),
    ]

    name = models.CharField(max_length=150)
    camera_code = models.CharField(max_length=40, unique=True, db_index=True)
    zone = models.ForeignKey(TrafficZone, on_delete=models.PROTECT, related_name="cameras")
    road_segment = models.ForeignKey(
        RoadSegment, on_delete=models.SET_NULL, null=True, blank=True, related_name="cameras"
    )
    location_description = models.CharField(max_length=255)
    latitude = models.FloatField(validators=[MinValueValidator(-90.0), MaxValueValidator(90.0)])
    longitude = models.FloatField(validators=[MinValueValidator(-180.0), MaxValueValidator(180.0)])
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    stream_type = models.CharField(max_length=20, choices=STREAM_TYPE_CHOICES, default=STREAM_RTSP)
    # Sensitive stream URL & credentials are write-only in serializers and never returned raw
    stream_url = models.CharField(max_length=500, blank=True)
    stream_username = models.CharField(max_length=120, blank=True)
    stream_password_encrypted = models.CharField(max_length=255, blank=True)

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_ONLINE, db_index=True
    )
    is_active = models.BooleanField(default=True, db_index=True)
    fps = models.PositiveSmallIntegerField(default=25)
    resolution = models.CharField(max_length=32, default="1920x1080")
    lane_config = models.JSONField(default=list, blank=True)
    last_heartbeat = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "tiq_cameras"
        ordering = ["camera_code"]
        indexes = [
            models.Index(fields=["zone", "status"]),
        ]

    def __str__(self):
        return f"{self.camera_code} - {self.name}"

    @property
    def masked_stream_url(self) -> str:
        """Return stream URL with embedded credentials redacted."""
        if not self.stream_url:
            return ""
        if "@" in self.stream_url and "://" in self.stream_url:
            scheme, rest = self.stream_url.split("://", 1)
            _, host_part = rest.split("@", 1)
            return f"{scheme}://***:***@{host_part}"
        return self.stream_url


class CameraHealthLog(TimeStampedModel):
    """Historical health and connectivity metrics for a camera."""

    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name="health_logs")
    status = models.CharField(max_length=20, choices=Camera.STATUS_CHOICES)
    latency_ms = models.FloatField(null=True, blank=True)
    packet_loss_pct = models.FloatField(default=0.0)
    frame_drop_rate = models.FloatField(default=0.0)
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "tiq_camera_health_logs"
        ordering = ["-created_at"]
