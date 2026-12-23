"""Test VehicleDetector detects moving vehicles in synthetic video frames."""
import cv2

from ai_engine.detection.detector import VehicleDetector
from ai_engine.video_utils import generate_synthetic_traffic_video


def test_detector_finds_moving_vehicles(tmp_path):
    vid = generate_synthetic_traffic_video(str(tmp_path / "det.avi"), num_frames=20, vehicle_count=4)
    cap = cv2.VideoCapture(vid)
    detector = VehicleDetector(backend="opencv", confidence_threshold=0.45)
    total = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        dets = detector.detect_frame(frame, num_lanes=4)
        total += len(dets)
        for d in dets:
            assert d.confidence >= 0.45
            assert d.lane_number in (1, 2, 3, 4)
    cap.release()
    assert total > 0
