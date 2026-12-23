"""Test TrafficPredictor outputs valid density, probability, and confidence intervals."""
from datetime import datetime

from ai_engine.prediction.predictor import TrafficPredictor


def test_predictor_uncertainty_bounds():
    predictor = TrafficPredictor()
    out = predictor.predict(
        timestamp=datetime(2026, 12, 23, 8, 45),
        current_density=62.0,
        vehicle_count=22,
        horizon_minutes=30,
    )
    assert 0.0 <= out.predicted_density <= 100.0
    assert 0.0 <= out.congestion_probability <= 1.0
    assert out.confidence_lower <= out.predicted_density <= out.confidence_upper
    assert out.expected_condition in ("low", "moderate", "heavy", "severe")
