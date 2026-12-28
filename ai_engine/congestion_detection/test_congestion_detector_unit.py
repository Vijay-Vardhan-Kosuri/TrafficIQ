"""Unit tests for CongestionDetector."""
from ai_engine.congestion_detection.detector import CongestionDetector, CongestionEvaluation


def test_congestion_detector_classifies_normal_and_severe():
    detector = CongestionDetector()
    normal = detector.evaluate(density_score=15.0, vehicle_accumulation=5, avg_speed_kmh=45.0)
    assert isinstance(normal, CongestionEvaluation)
    assert normal.severity == "normal"
    assert normal.is_congested is False

    severe = detector.evaluate(density_score=88.0, vehicle_accumulation=30, avg_speed_kmh=8.0)
    assert severe.severity == "severe"
    assert severe.is_congested is True
    assert severe.speed_measurable is True


def test_congestion_detector_handles_unmeasurable_speed():
    detector = CongestionDetector()
    res = detector.evaluate(density_score=65.0, vehicle_accumulation=20, avg_speed_kmh=None)
    assert res.speed_measurable is False
    assert res.severity in ("heavy", "severe")
