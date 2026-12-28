"""Unit tests for cameras serializers."""
from apps.cameras.serializers import CameraSerializer, RoadSegmentSerializer, TrafficZoneSerializer


def test_camera_serializers_define_expected_fields():
    assert "name" in TrafficZoneSerializer.Meta.fields
    assert "name" in RoadSegmentSerializer.Meta.fields
    assert "stream_url" in CameraSerializer.Meta.fields
