"""Test CentroidIOUTracker prevents duplicate counting across consecutive frames."""
from ai_engine.detection.detector import DetectionResult
from ai_engine.tracking.tracker import CentroidIOUTracker


def test_tracker_maintains_single_id_across_frames():
    tracker = CentroidIOUTracker()
    for f_idx in range(10):
        det = DetectionResult(vehicle_class="car", confidence=0.85, bbox=(100.0 + f_idx * 4.0, 80.0, 50.0, 30.0), lane_number=1)
        pairs = tracker.update(f_idx, [det])
        assert len(pairs) == 1
        assert pairs[0][0] == 1
    assert len(tracker.all_tracks()) == 1
