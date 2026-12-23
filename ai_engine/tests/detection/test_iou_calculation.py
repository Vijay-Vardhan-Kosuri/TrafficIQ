"""Test compute_iou boundary values."""
from ai_engine.tracking.tracker import compute_iou


def test_compute_iou_identical_and_disjoint():
    assert compute_iou((0, 0, 10, 10), (0, 0, 10, 10)) == 1.0
    assert compute_iou((0, 0, 10, 10), (50, 50, 10, 10)) == 0.0
    assert 0.0 < compute_iou((0, 0, 10, 10), (5, 5, 10, 10)) < 1.0
