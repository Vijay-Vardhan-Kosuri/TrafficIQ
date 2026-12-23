"""Test TrafficPredictor model save and load persistence."""
from datetime import datetime

from ai_engine.prediction.predictor import TrafficPredictor


def test_predictor_save_and_load(tmp_path):
    model_file = tmp_path / "rf_model.joblib"
    p1 = TrafficPredictor()
    p1.train()
    p1.save(str(model_file))

    p2 = TrafficPredictor(model_path=str(model_file))
    out = p2.predict(timestamp=datetime(2026, 12, 23, 9, 0), current_density=50.0, horizon_minutes=15)
    assert 0.0 <= out.predicted_density <= 100.0
