"""Unit tests for TrafficPredictor."""
from datetime import datetime

from ai_engine.prediction.predictor import FEATURE_COLUMNS, TrafficPredictor


def test_feature_columns_defined():
    assert "current_density" in FEATURE_COLUMNS
    assert "horizon_minutes" in FEATURE_COLUMNS


def test_traffic_predictor_instantiates_and_predicts():
    predictor = TrafficPredictor()
    out = predictor.predict(
        timestamp=datetime(2026, 12, 28, 17, 0),
        current_density=65.0,
        rolling_mean_density=60.0,
        rolling_std_density=5.0,
        vehicle_count=22,
        horizon_minutes=15,
    )
    assert 0.0 <= out.predicted_density <= 100.0
    assert 0.0 <= out.congestion_probability <= 1.0
