"""Unit tests for VehicleDetector and COCO mapping."""
import numpy as np

from ai_engine.detection.detector import (
    COCO_VEHICLE_MAP,
    SUPPORTED_VEHICLE_CLASSES,
    VehicleDetector,
)


def test_coco_vehicle_map_contains_expected_classes():
    assert COCO_VEHICLE_MAP[2] == "car"
    assert "truck" in SUPPORTED_VEHICLE_CLASSES


def test_vehicle_detector_handles_blank_frame():
    detector = VehicleDetector(backend="opencv", confidence_threshold=0.5)
    blank = np.zeros((120, 160, 3), dtype=np.uint8)
    detections = detector.detect_frame(blank)
    assert detections == []
