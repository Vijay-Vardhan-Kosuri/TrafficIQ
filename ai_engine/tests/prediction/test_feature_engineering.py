"""Test feature engineering extracts weekend and rush hour flags."""
from datetime import datetime

from ai_engine.prediction.predictor import TrafficPredictor


def test_feature_row_weekend_detection():
    sat = TrafficPredictor.build_feature_row(datetime(2026, 12, 26, 18, 0), current_density=40.0)
    wed = TrafficPredictor.build_feature_row(datetime(2026, 12, 23, 18, 0), current_density=40.0)
    assert sat["is_weekend"] == 1
    assert wed["is_weekend"] == 0
    assert wed["hour"] == 18
