"""Test CongestionDetector marks speed_measurable=False when speed is None."""
from ai_engine.congestion_detection.detector import CongestionDetector


def test_unmeasurable_speed_not_fabricated():
    cd = CongestionDetector()
    res = cd.evaluate(density_score=70.0, vehicle_accumulation=24, avg_speed_kmh=None)
    assert res.speed_measurable is False
    assert res.avg_speed_kmh is None
    assert res.is_congested is True
