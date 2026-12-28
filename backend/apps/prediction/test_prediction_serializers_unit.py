"""Unit tests for traffic prediction serializer."""
from apps.prediction.views import TrafficPredictionSerializer


def test_traffic_prediction_serializer_fields():
    fields = TrafficPredictionSerializer.Meta.fields
    assert "predicted_density" in fields
    assert "horizon_minutes" in fields
