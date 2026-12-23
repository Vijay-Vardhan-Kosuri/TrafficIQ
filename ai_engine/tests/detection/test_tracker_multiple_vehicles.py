"""Test CentroidIOUTracker assigns distinct IDs to separate vehicles."""
from ai_engine.detection.detector import DetectionResult
from ai_engine.tracking.tracker import CentroidIOUTracker


def test_tracker_distinguishes_multiple_vehicles():
    tracker = CentroidIOUTracker()
    d1 = DetectionResult(vehicle_class="car", confidence=0.9, bbox=(20, 40, 50, 30), lane_number=1)
    d2 = DetectionResult(vehicle_class="truck", confidence=0.88, bbox=(320, 200, 80, 45), lane_number=3)
    pairs = tracker.update(0, [d1, d2])
    assert {p[0] for p in pairs} == {1, 2}
    assert len(tracker.all_tracks()) == 2
