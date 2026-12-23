"""Test CongestionDetector reason string includes diagnostic context."""
from ai_engine.congestion_detection.detector import CongestionDetector


def test_congestion_reason_explanation():
    cd = CongestionDetector()
    res = cd.evaluate(density_score=88.0, vehicle_accumulation=31)
    assert "88.0" in res.reason
    assert "severe" in res.reason.lower()
