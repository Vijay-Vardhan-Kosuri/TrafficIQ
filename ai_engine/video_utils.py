"""Video generation & frame processing utilities for TrafficIQ."""

from pathlib import Path

import cv2
import numpy as np


def generate_synthetic_traffic_video(
    output_path: str,
    width: int = 640,
    height: int = 360,
    fps: int = 15,
    num_frames: int = 45,
    vehicle_count: int = 6,
) -> str:
    """
    Generate a deterministic synthetic traffic video (AVI/MP4) with moving vehicles
    on a multi-lane roadway for testing and local demonstration.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    fourcc = cv2.VideoWriter_fourcc(*"MJPG")
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    if not writer.isOpened():
        raise RuntimeError(f"Failed to open VideoWriter for {output_path}")

    rng = np.random.default_rng(123)
    vehicles = []
    for idx in range(vehicle_count):
        lane = idx % 4
        y_base = int(50 + lane * 75)
        w = int(rng.integers(44, 78))
        h = int(rng.integers(26, 40))
        x_start = int((idx * 95) % (width - w))
        speed = int(rng.integers(5, 11))
        color = (int(rng.integers(60, 240)), int(rng.integers(60, 240)), int(rng.integers(60, 240)))
        vehicles.append([x_start, y_base, w, h, speed, color])

    for _ in range(num_frames):
        frame = np.full((height, width, 3), 58, dtype=np.uint8)
        # Draw lane markings
        for lane_y in (110, 185, 260):
            for dash_x in range(0, width, 48):
                cv2.line(frame, (dash_x, lane_y), (dash_x + 24, lane_y), (210, 210, 210), 2)

        for v in vehicles:
            v[0] = (v[0] + v[4]) % (width + 40)
            x = v[0] - 40
            if x + v[2] > 0 and x < width:
                cv2.rectangle(
                    frame, (max(0, x), v[1]), (min(width - 1, x + v[2]), v[1] + v[3]), v[5], -1
                )
        writer.write(frame)

    writer.release()
    return output_path
