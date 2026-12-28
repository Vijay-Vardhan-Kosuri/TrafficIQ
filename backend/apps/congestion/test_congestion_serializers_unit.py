"""Unit tests for congestion event serializer."""
from apps.congestion.views import CongestionEventSerializer


def test_congestion_event_serializer_fields():
    fields = CongestionEventSerializer.Meta.fields
    assert "severity" in fields
    assert "camera" in fields
