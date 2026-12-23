"""Test custom thresholds alter density classification."""
from ai_engine.density_estimation.estimator import TrafficDensityEstimator


def test_custom_thresholds_override_defaults():
    est = TrafficDensityEstimator(thresholds={"low_max": 5, "moderate_max": 10, "high_max": 20})
    assert est.classify(25.0) == "critical"
