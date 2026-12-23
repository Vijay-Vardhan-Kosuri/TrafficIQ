"""Vehicle detection module supporting YOLO and OpenCV computer vision backends."""

import logging
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

logger = logging.getLogger("traffic_iq.ai.detection")

SUPPORTED_VEHICLE_CLASSES = ("car", "motorcycle", "bus", "truck", "bicycle", "other")

# COCO class ID -> TrafficIQ vehicle category mapping
COCO_VEHICLE_MAP = {
    1: "bicycle",
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
}


@dataclass
class DetectionResult:
    """Single detected vehicle bounding box and classification."""

    vehicle_class: str
    confidence: float
    bbox: tuple[float, float, float, float]  # x, y, w, h
    lane_number: int | None = None


class VehicleDetector:
    """
    Hybrid vehicle detector supporting Ultralytics YOLO and OpenCV MOG2/Contour fallback.
    """

    def __init__(
        self,
        backend: str = "auto",
        confidence_threshold: float = 0.45,
        model_path: str | None = None,
    ):
        self.confidence_threshold = float(confidence_threshold)
        self.model_path = model_path
        self.backend = backend
        self._yolo_model = None
        self._bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=120, varThreshold=36, detectShadows=False
        )
        self._init_backend()

    def _init_backend(self):
        if self.backend in ("auto", "yolo"):
            try:
                if self.model_path and Path(self.model_path).exists():
                    from ultralytics import YOLO  # type: ignore

                    self._yolo_model = YOLO(self.model_path)
                    self.backend = "yolo"
                    logger.info("Initialized YOLO vehicle detector from %s", self.model_path)
                    return
            except Exception as exc:
                logger.warning(
                    "YOLO backend unavailable (%s); falling back to OpenCV CV detector.", exc
                )
        self.backend = "opencv"

    @staticmethod
    def _classify_contour_box(w: float, h: float, area: float) -> str:
        aspect = w / max(h, 1.0)
        if area < 900:
            return "bicycle" if aspect < 1.3 else "motorcycle"
        if area < 3800:
            return "car"
        if area < 7500:
            return "truck" if aspect > 1.35 else "bus"
        return "bus" if aspect > 1.6 else "truck"

    @staticmethod
    def _infer_lane(x_center: float, frame_width: int, num_lanes: int = 4) -> int:
        if frame_width <= 0 or num_lanes <= 0:
            return 1
        lane_width = frame_width / num_lanes
        lane = int(x_center // lane_width) + 1
        return max(1, min(num_lanes, lane))

    def detect_frame(self, frame: np.ndarray, num_lanes: int = 4) -> list[DetectionResult]:
        """Detect and classify vehicles in a single BGR video frame."""
        if frame is None or frame.size == 0:
            return []

        height, width = frame.shape[:2]

        if self._yolo_model is not None and self.backend == "yolo":
            results = self._yolo_model.predict(frame, conf=self.confidence_threshold, verbose=False)
            detections: list[DetectionResult] = []
            for res in results:
                for box in getattr(res, "boxes", []):
                    cls_id = int(box.cls[0])
                    if cls_id not in COCO_VEHICLE_MAP:
                        continue
                    conf = float(box.conf[0])
                    if conf < self.confidence_threshold:
                        continue
                    x1, y1, x2, y2 = [float(v) for v in box.xyxy[0]]
                    w = max(1.0, x2 - x1)
                    h = max(1.0, y2 - y1)
                    lane = self._infer_lane(x1 + w / 2.0, width, num_lanes)
                    detections.append(
                        DetectionResult(
                            vehicle_class=COCO_VEHICLE_MAP[cls_id],
                            confidence=round(conf, 4),
                            bbox=(round(x1, 2), round(y1, 2), round(w, 2), round(h, 2)),
                            lane_number=lane,
                        )
                    )
            return detections

        return self._detect_opencv(frame, width, height, num_lanes)

    def _detect_opencv(
        self, frame: np.ndarray, width: int, height: int, num_lanes: int
    ) -> list[DetectionResult]:
        """Deterministic OpenCV motion + foreground contour vehicle detector."""
        fg_mask = self._bg_subtractor.apply(frame)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        cleaned = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel)
        cleaned = cv2.dilate(cleaned, kernel, iterations=2)

        contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        detections: list[DetectionResult] = []

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 450 or area > (width * height * 0.45):
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            if w < 16 or h < 14:
                continue
            # Heuristic confidence scaled by contour solidity & size stability
            hull_area = cv2.contourArea(cv2.convexHull(cnt))
            solidity = float(area) / max(hull_area, 1.0)
            conf = min(0.96, max(0.45, 0.52 + 0.42 * solidity))
            if conf < self.confidence_threshold:
                continue
            v_class = self._classify_contour_box(float(w), float(h), float(area))
            lane = self._infer_lane(x + w / 2.0, width, num_lanes)
            detections.append(
                DetectionResult(
                    vehicle_class=v_class,
                    confidence=round(conf, 4),
                    bbox=(float(x), float(y), float(w), float(h)),
                    lane_number=lane,
                )
            )
        return detections
