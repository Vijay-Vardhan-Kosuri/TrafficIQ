"""Test TrafficPredictor handles missing values via SimpleImputer."""
from datetime import datetime

import numpy as np

from ai_engine.prediction.predictor import TrafficPredictor


def test_predictor_handles_missing_rolling_values():
    predictor = TrafficPredictor()
    df = predictor.generate_baseline_training_data(n_samples=60)
    df.loc[0:5, "rolling_mean_density"] = np.nan
    metrics = predictor.train(df)
    assert metrics.sample_count > 0
    out = predictor.predict(timestamp=datetime(2026, 12, 23, 17, 30), current_density=55.0)
    assert 0.0 <= out.predicted_density <= 100.0
