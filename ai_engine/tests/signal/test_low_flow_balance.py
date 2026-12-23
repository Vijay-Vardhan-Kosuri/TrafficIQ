"""Test SignalOptimizer reduces green time slightly on low flow."""
from ai_engine.signal_optimization.optimizer import SignalOptimizer


def test_optimizer_low_flow_balance():
    opt = SignalOptimizer()
    cur = {"green_duration_sec": 45, "yellow_duration_sec": 4, "red_duration_sec": 40, "cycle_length_sec": 89}
    res = opt.recommend(cur, density_score=10.0, congestion_severity="normal")
    assert res.recommended_config["green_duration_sec"] < 45
