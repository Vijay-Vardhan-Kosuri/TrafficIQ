"""Test TrafficPredictor training and evaluation metrics."""
from ai_engine.prediction.predictor import TrafficPredictor


def test_predictor_trains_and_produces_valid_metrics():
    predictor = TrafficPredictor()
    metrics = predictor.train()
    assert metrics.sample_count > 0
    assert metrics.mae >= 0.0
    assert metrics.rmse >= metrics.mae
    assert metrics.r2 > 0.5
