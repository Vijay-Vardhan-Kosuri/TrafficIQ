"""Unit tests for signal optimization serializers."""
from apps.signal_optimization.views import (
    SignalConfigurationSerializer,
    SignalRecommendationSerializer,
)


def test_signal_serializers_fields():
    assert "green_duration_sec" in SignalConfigurationSerializer.Meta.fields
    assert "status" in SignalRecommendationSerializer.Meta.fields
