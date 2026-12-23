"""Test CongestionDetector classifies normal, slow, heavy, and severe levels."""
from ai_engine.congestion_detection.detector import CongestionDetector


def test_congestion_severity_levels():
    cd = CongestionDetector()
    assert cd.evaluate(density_score=15.0, vehicle_accumulation=4).severity == "normal"
    assert cd.evaluate(density_score=40.0, vehicle_accumulation=12).severity == "slow"
    assert cd.evaluate(density_score=65.0, vehicle_accumulation=22).severity == "heavy"
    assert cd.evaluate(density_score=85.0, vehicle_accumulation=30).severity == "severe"
