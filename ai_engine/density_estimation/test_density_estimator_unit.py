"""Unit tests for TrafficDensityEstimator."""
from ai_engine.density_estimation.estimator import DensityEstimationResult, TrafficDensityEstimator


def test_density_estimator_classify_and_clamp():
    estimator = TrafficDensityEstimator(road_capacity_vehicles=20)
    assert estimator.classify(10.0) == "low"
    assert estimator.classify(25.0) == "moderate"
    assert estimator.classify(50.0) == "high"
    assert estimator.classify(85.0) == "critical"

    res = estimator.estimate(vehicle_count=40, lane_counts={1: 15, 2: 25}, lanes_total=2)
    assert isinstance(res, DensityEstimationResult)
    assert 0.0 <= res.density_score <= 100.0
    assert res.density_level == "critical"
