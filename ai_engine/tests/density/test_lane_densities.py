"""Test lane-wise density calculation."""
from ai_engine.density_estimation.estimator import TrafficDensityEstimator


def test_lane_wise_density_breakdown():
    est = TrafficDensityEstimator(road_capacity_vehicles=40)
    res = est.estimate(vehicle_count=20, lane_counts={1: 10, 2: 5, 3: 5}, lanes_total=4)
    assert res.density_score == 50.0
    assert res.lane_densities["lane_1"] == 100.0
    assert res.lane_densities["lane_2"] == 50.0
