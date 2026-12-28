"""Unit tests for CentroidIOUTracker and compute_iou."""
from ai_engine.detection.detector import DetectionResult
from ai_engine.tracking.tracker import CentroidIOUTracker, compute_iou


def test_compute_iou_identical_and_disjoint():
    box = (10.0, 20.0, 50.0, 40.0)
    assert compute_iou(box, box) == 1.0
    assert compute_iou(box, (200.0, 200.0, 20.0, 20.0)) == 0.0


def test_centroid_iou_tracker_tracks_across_frames():
    tracker = CentroidIOUTracker(iou_threshold=0.3, max_missed=2)
    det1 = DetectionResult(vehicle_class="car", confidence=0.9, bbox=(100, 100, 40, 30), lane_number=1)
    det2 = DetectionResult(vehicle_class="car", confidence=0.85, bbox=(104, 102, 40, 30), lane_number=1)
    t1 = tracker.update(0, [det1])
    t2 = tracker.update(1, [det2])
    assert len(t1) == 1
    assert len(t2) == 1
    assert t1[0][0] == t2[0][0]
    assert t2[0][1].vehicle_class == "car"
