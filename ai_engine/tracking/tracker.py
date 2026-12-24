"""Multi-frame IoU & Centroid vehicle tracker preventing duplicate counting."""

import math
from collections import Counter
from dataclasses import dataclass, field

from ai_engine.detection.detector import DetectionResult


@dataclass
class TrackState:
    """Internal state for a tracked vehicle across frames."""

    tracker_id: int
    bbox: tuple[float, float, float, float]
    first_frame: int
    last_frame: int
    class_votes: Counter = field(default_factory=Counter)
    confidences: list[float] = field(default_factory=list)
    centroids: list[tuple[int, float, float]] = field(default_factory=list)
    lane_number: int | None = None
    missed_frames: int = 0

    @property
    def primary_class(self) -> str:
        if not self.class_votes:
            return "car"
        return self.class_votes.most_common(1)[0][0]

    @property
    def avg_confidence(self) -> float:
        if not self.confidences:
            return 0.0
        return round(sum(self.confidences) / len(self.confidences), 4)

    def estimate_speed_kmh(self, fps: float, meters_per_pixel: float | None = None) -> float | None:
        """
        Estimate speed only when calibration (meters_per_pixel) is known
        and at least 2 observations exist; otherwise return None.
        """
        if meters_per_pixel is None or meters_per_pixel <= 0 or fps <= 0:
            return None
        if len(self.centroids) < 2:
            return None
        f0, x0, y0 = self.centroids[0]
        f1, x1, y1 = self.centroids[-1]
        frame_delta = f1 - f0
        if frame_delta <= 0:
            return None
        px_dist = math.hypot(x1 - x0, y1 - y0)
        dt_sec = frame_delta / fps
        mps = (px_dist * meters_per_pixel) / dt_sec
        return round(mps * 3.6, 2)


def compute_iou(
    box_a: tuple[float, float, float, float], box_b: tuple[float, float, float, float]
) -> float:
    """Compute Intersection-over-Union for (x, y, w, h) bounding boxes."""
    ax, ay, aw, ah = box_a
    bx, by, bw, bh = box_b
    ax2, ay2 = ax + aw, ay + ah
    bx2, by2 = bx + bw, by + bh

    ix1, iy1 = max(ax, bx), max(ay, by)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    if inter <= 0.0:
        return 0.0
    union = aw * ah + bw * bh - inter
    return inter / max(union, 1e-6)


class CentroidIOUTracker:
    """Associates detections across consecutive frames using IoU and centroid proximity."""

    def __init__(
        self, iou_threshold: float = 0.25, max_distance: float = 75.0, max_missed: int = 12
    ):
        self.iou_threshold = iou_threshold
        self.max_distance = max_distance
        self.max_missed = max_missed
        self._next_id = 1
        self.active_tracks: dict[int, TrackState] = {}
        self.completed_tracks: dict[int, TrackState] = {}

    @staticmethod
    def _centroid(bbox: tuple[float, float, float, float]) -> tuple[float, float]:
        x, y, w, h = bbox
        return (x + w / 2.0, y + h / 2.0)

    def update(
        self, frame_number: int, detections: list[DetectionResult]
    ) -> list[tuple[int, DetectionResult]]:
        """Match current frame detections to active tracks and return (tracker_id, detection) pairs."""
        matched_pairs: list[tuple[int, DetectionResult]] = []
        used_track_ids: set[int] = set()
        unmatched_detections: list[DetectionResult] = []

        for det in detections:
            best_tid = None
            best_score = -1.0
            dcx, dcy = self._centroid(det.bbox)

            for tid, track in self.active_tracks.items():
                if tid in used_track_ids:
                    continue
                iou = compute_iou(track.bbox, det.bbox)
                tcx, tcy = self._centroid(track.bbox)
                dist = math.hypot(dcx - tcx, dcy - tcy)

                if iou >= self.iou_threshold:
                    score = iou + 1.0
                elif dist <= self.max_distance:
                    score = 1.0 - (dist / (self.max_distance + 1.0))
                else:
                    continue

                if score > best_score:
                    best_score = score
                    best_tid = tid

            if best_tid is not None:
                track = self.active_tracks[best_tid]
                track.bbox = det.bbox
                track.last_frame = frame_number
                track.missed_frames = 0
                track.class_votes[det.vehicle_class] += 1
                track.confidences.append(det.confidence)
                track.centroids.append((frame_number, dcx, dcy))
                if det.lane_number is not None:
                    track.lane_number = det.lane_number
                used_track_ids.add(best_tid)
                matched_pairs.append((best_tid, det))
            else:
                unmatched_detections.append(det)

        # Age unmatched tracks
        for tid in list(self.active_tracks.keys()):
            if tid not in used_track_ids:
                track = self.active_tracks[tid]
                track.missed_frames += 1
                if track.missed_frames > self.max_missed:
                    self.completed_tracks[tid] = self.active_tracks.pop(tid)

        # Register new tracks
        for det in unmatched_detections:
            tid = self._next_id
            self._next_id += 1
            cx, cy = self._centroid(det.bbox)
            track = TrackState(
                tracker_id=tid,
                bbox=det.bbox,
                first_frame=frame_number,
                last_frame=frame_number,
                lane_number=det.lane_number,
            )
            track.class_votes[det.vehicle_class] += 1
            track.confidences.append(det.confidence)
            track.centroids.append((frame_number, cx, cy))
            self.active_tracks[tid] = track
            matched_pairs.append((tid, det))

        return matched_pairs

    def all_tracks(self) -> list[TrackState]:
        """Return all tracks (active + completed) sorted by tracker_id."""
        combined = {**self.completed_tracks, **self.active_tracks}
        return [combined[k] for k in sorted(combined.keys())]
