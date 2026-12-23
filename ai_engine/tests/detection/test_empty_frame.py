"""Test VehicleDetector handles empty or None frames gracefully."""
import numpy as np

from ai_engine.detection.detector import VehicleDetector


def test_detector_empty_frame_returns_empty_list():
    detector = VehicleDetector(backend="opencv")
    assert detector.detect_frame(None) == []
    assert detector.detect_frame(np.array([])) == []
