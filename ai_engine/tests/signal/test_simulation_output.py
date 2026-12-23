"""Test SignalOptimizer simulation mode never performs physical actuation."""
from ai_engine.signal_optimization.optimizer import SignalOptimizer


def test_signal_simulation_mode_output():
    cur = {"green_duration_sec": 35, "cycle_length_sec": 85}
    rec = {"green_duration_sec": 50, "cycle_length_sec": 90}
    sim = SignalOptimizer.simulate(cur, rec, current_density=70.0, vehicle_count=24)
    assert sim["simulation_mode"] is True
    assert sim["physical_actuation"] is False
    assert sim["safety_constraints_passed"] is True
    assert sim["throughput_change_pct"] > 0
