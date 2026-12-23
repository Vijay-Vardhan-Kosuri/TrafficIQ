"""Test CongestionDetector incorporates measured speed when available."""
from ai_engine.congestion_detection.detector import CongestionDetector


def test_measured_slow_speed_escalates_severity():
    cd = CongestionDetector()
    res = cd.evaluate(density_score=20.0, vehicle_accumulation=8, avg_speed_kmh=12.0)
    assert res.speed_measurable is True
    assert res.severity == "heavy"
