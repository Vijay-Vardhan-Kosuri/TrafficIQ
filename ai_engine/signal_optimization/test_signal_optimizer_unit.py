"""Unit tests for SignalOptimizer."""
from ai_engine.signal_optimization.optimizer import SignalOptimizer, SignalRecommendationResult


def test_signal_optimizer_respects_safety_constraints_and_human_approval():
    optimizer = SignalOptimizer()
    current = {"green_duration_sec": 40, "yellow_duration_sec": 4, "red_duration_sec": 45}
    rec = optimizer.recommend(
        current_config=current,
        density_score=82.0,
        congestion_severity="severe",
        lane_densities={"lane_1": 85.0, "lane_2": 30.0},
    )
    assert isinstance(rec, SignalRecommendationResult)
    assert rec.requires_human_approval is True
    g = rec.recommended_config["green_duration_sec"]
    r = rec.recommended_config["red_duration_sec"]
    assert 15 <= g <= 90
    assert 15 <= r <= 120
