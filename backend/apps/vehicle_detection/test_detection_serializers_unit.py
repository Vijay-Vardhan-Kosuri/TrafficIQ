"""Unit tests for vehicle detection serializers."""
from apps.vehicle_detection.serializers import (
    MLModelVersionSerializer,
    VehicleDetectionSerializer,
    VehicleTrackSerializer,
)


def test_vehicle_detection_serializers_fields():
    assert "vehicle_class" in VehicleDetectionSerializer.Meta.fields
    assert "tracker_id" in VehicleTrackSerializer.Meta.fields
    assert "version" in MLModelVersionSerializer.Meta.fields
