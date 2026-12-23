"""Test SignalOptimizer respects min/max safety constraints."""
from ai_engine.signal_optimization.optimizer import SignalOptimizer


def test_optimizer_clamps_to_safety_constraints():
    opt = SignalOptimizer(constraints={"min_green_sec": 20, "max_green_sec": 70, "min_red_sec": 20, "max_red_sec": 90})
    cur = {"green_duration_sec": 65, "yellow_duration_sec": 4, "red_duration_sec": 22, "cycle_length_sec": 91}
    res = opt.recommend(cur, density_score=95.0, congestion_severity="severe")
    assert res.recommended_config["green_duration_sec"] <= 70
    assert res.recommended_config["red_duration_sec"] >= 20
