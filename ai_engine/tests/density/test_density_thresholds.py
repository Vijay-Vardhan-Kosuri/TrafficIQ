"""Test density classification follows configurable thresholds."""
from ai_engine.density_estimation.estimator import TrafficDensityEstimator


def test_density_classification_boundaries():
    est = TrafficDensityEstimator(thresholds={"low_max": 15, "moderate_max": 35, "high_max": 60})
    assert est.classify(15.0) == "low"
    assert est.classify(15.1) == "moderate"
    assert est.classify(35.0) == "moderate"
    assert est.classify(60.0) == "high"
    assert est.classify(60.1) == "critical"
