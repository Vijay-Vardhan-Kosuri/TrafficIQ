"""Test vehicle contour classification categories."""
from ai_engine.detection.detector import VehicleDetector


def test_classify_contour_box_categories():
    assert VehicleDetector._classify_contour_box(25, 25, 600) == "bicycle"
    assert VehicleDetector._classify_contour_box(40, 20, 750) == "motorcycle"
    assert VehicleDetector._classify_contour_box(60, 35, 2100) == "car"
    assert VehicleDetector._classify_contour_box(90, 60, 5400) == "truck"
    assert VehicleDetector._classify_contour_box(160, 55, 8800) == "bus"
