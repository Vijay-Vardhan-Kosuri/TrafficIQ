"""Test density score caps at 100 and floors at 0."""
from ai_engine.density_estimation.estimator import TrafficDensityEstimator


def test_density_score_clamping():
    est = TrafficDensityEstimator(road_capacity_vehicles=10)
    assert est.estimate(vehicle_count=0).density_score == 0.0
    assert est.estimate(vehicle_count=50).density_score == 100.0
