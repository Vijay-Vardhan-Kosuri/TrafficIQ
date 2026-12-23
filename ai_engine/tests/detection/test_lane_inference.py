"""Test lane inference from bounding box horizontal center."""
from ai_engine.detection.detector import VehicleDetector


def test_infer_lane_boundaries():
    assert VehicleDetector._infer_lane(10, 640, 4) == 1
    assert VehicleDetector._infer_lane(200, 640, 4) == 2
    assert VehicleDetector._infer_lane(400, 640, 4) == 3
    assert VehicleDetector._infer_lane(620, 640, 4) == 4
