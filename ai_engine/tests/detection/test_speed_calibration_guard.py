"""Test speed estimation returns None when uncalibrated."""
from ai_engine.tracking.tracker import TrackState


def test_uncalibrated_speed_returns_none():
    ts = TrackState(tracker_id=1, bbox=(0, 0, 40, 20), first_frame=0, last_frame=10)
    ts.centroids = [(0, 20, 10), (10, 80, 10)]
    assert ts.estimate_speed_kmh(fps=15.0, meters_per_pixel=None) is None
    assert ts.estimate_speed_kmh(fps=15.0, meters_per_pixel=0.05) is not None
