"""Test SignalOptimizer increases green phase for severe congestion."""
from ai_engine.signal_optimization.optimizer import SignalOptimizer


def test_optimizer_increases_green_on_severe_congestion():
    opt = SignalOptimizer()
    cur = {"green_duration_sec": 40, "yellow_duration_sec": 4, "red_duration_sec": 45, "cycle_length_sec": 89}
    res = opt.recommend(cur, density_score=85.0, congestion_severity="severe", lane_densities={"lane_1": 90.0, "lane_2": 40.0})
    assert res.recommended_config["green_duration_sec"] > 40
    assert res.priority_lane == "Lane 1"
    assert res.requires_human_approval is True
