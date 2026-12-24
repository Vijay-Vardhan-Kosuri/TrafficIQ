"""Celery asynchronous task executing the full OpenCV/AI video analytics pipeline."""

import logging
from collections import Counter
from datetime import timedelta

import cv2
from celery import shared_task
from django.conf import settings
from django.utils import timezone

from ai_engine.congestion_detection.detector import CongestionDetector
from ai_engine.density_estimation.estimator import TrafficDensityEstimator
from ai_engine.detection.detector import VehicleDetector
from ai_engine.prediction.predictor import TrafficPredictor
from ai_engine.signal_optimization.optimizer import SignalOptimizer
from ai_engine.tracking.tracker import CentroidIOUTracker
from apps.congestion.models import CongestionEvent
from apps.core.consumers import broadcast_traffic_event
from apps.notifications.models import Notification
from apps.prediction.models import TrafficPrediction
from apps.settings.models import get_setting_value
from apps.signal_optimization.models import SignalConfiguration, SignalRecommendation
from apps.traffic_density.models import TrafficDensityRecord
from apps.vehicle_detection.models import MLModelVersion, VehicleDetection, VehicleTrack
from apps.video_processing.models import VideoProcessingJob

logger = logging.getLogger("traffic_iq.video_pipeline")


@shared_task(bind=True, max_retries=2)
def process_video_task(self, job_id: str):
    """Process an uploaded traffic video through detection, tracking, density, congestion, prediction & signal optimization."""
    job = VideoProcessingJob.objects.select_related(
        "video", "camera", "camera__road_segment", "camera__zone"
    ).get(id=job_id)
    job.status = VideoProcessingJob.STATUS_PROCESSING
    job.started_at = timezone.now()
    job.progress_pct = 5.0
    job.processing_logs = [
        *job.processing_logs,
        f"[{timezone.now().isoformat()}] Starting CV pipeline",
    ]
    job.save(
        update_fields=["status", "started_at", "progress_pct", "processing_logs", "updated_at"]
    )

    broadcast_traffic_event(
        "job_progress", {"job_id": str(job.id), "status": "processing", "progress_pct": 5.0}
    )

    try:
        video_path = job.video.file.path
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise RuntimeError(f"Unable to open video file at {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS) or 15.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 640)
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 360)

        job.video.fps = fps
        job.video.frame_count = total_frames
        job.video.duration_seconds = round(total_frames / max(fps, 1.0), 2)
        job.video.resolution = f"{width}x{height}"
        job.video.save(
            update_fields=["fps", "frame_count", "duration_seconds", "resolution", "updated_at"]
        )

        job.total_frames = total_frames
        job.save(update_fields=["total_frames", "updated_at"])

        detector = VehicleDetector(
            backend=getattr(settings, "CV_DETECTION_BACKEND", "auto"),
            confidence_threshold=job.confidence_threshold,
            model_path=getattr(settings, "YOLO_MODEL_PATH", None),
        )
        tracker = CentroidIOUTracker()

        model_ver, _ = MLModelVersion.objects.get_or_create(
            name=f"TrafficIQ-{detector.backend.upper()}",
            version="1.0.0",
            defaults={"model_type": MLModelVersion.TYPE_DETECTION, "framework": detector.backend},
        )

        num_lanes = (
            job.camera.road_segment.lanes_count if (job.camera and job.camera.road_segment) else 4
        )
        sample_rate = max(1, int(job.frame_sample_rate))

        frame_idx = 0
        frames_processed = 0
        raw_detections_buffer = []
        lane_counts: Counter = Counter()

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if frame_idx % sample_rate == 0:
                dets = detector.detect_frame(frame, num_lanes=num_lanes)
                matched = tracker.update(frame_idx, dets)
                timestamp_sec = round(frame_idx / max(fps, 1.0), 2)
                for tid, det in matched:
                    raw_detections_buffer.append((tid, frame_idx, timestamp_sec, det))
                    if det.lane_number:
                        lane_counts[det.lane_number] += 1
                frames_processed += 1
            frame_idx += 1

        cap.release()

        # Persist unique VehicleTrack records (prevents duplicate counting across frames)
        tracks = tracker.all_tracks()
        track_db_map = {}
        for tr in tracks:
            db_track = VehicleTrack.objects.create(
                job=job,
                camera=job.camera,
                tracker_id=tr.tracker_id,
                vehicle_class=tr.primary_class,
                first_frame=tr.first_frame,
                last_frame=tr.last_frame,
                avg_confidence=tr.avg_confidence,
                estimated_speed_kmh=None,  # No uncalibrated pixel-to-meter assumption
                lane_number=tr.lane_number,
            )
            track_db_map[tr.tracker_id] = db_track

        detection_objs = [
            VehicleDetection(
                job=job,
                camera=job.camera,
                track=track_db_map.get(tid),
                model_version=model_ver,
                frame_number=f_num,
                timestamp_sec=t_sec,
                vehicle_class=det.vehicle_class,
                confidence=det.confidence,
                bbox_x=det.bbox[0],
                bbox_y=det.bbox[1],
                bbox_w=det.bbox[2],
                bbox_h=det.bbox[3],
                lane_number=det.lane_number,
            )
            for tid, f_num, t_sec, det in raw_detections_buffer
        ]
        VehicleDetection.objects.bulk_create(detection_objs, batch_size=500)

        unique_vehicle_count = len(tracks)

        # Density Estimation
        if job.camera:
            density_thresholds = get_setting_value("density.thresholds")
            estimator = TrafficDensityEstimator(thresholds=density_thresholds)
            # Normalize per sampled window so short clips also produce realistic scores
            effective_count = max(
                unique_vehicle_count, len(detection_objs) // max(1, frames_processed)
            )
            density_res = estimator.estimate(
                vehicle_count=effective_count,
                lane_counts=dict(lane_counts),
                lanes_total=num_lanes,
            )
            now = timezone.now()
            TrafficDensityRecord.objects.create(
                camera=job.camera,
                road_segment=job.camera.road_segment,
                job=job,
                vehicle_count=effective_count,
                density_score=density_res.density_score,
                density_level=density_res.density_level,
                lane_densities=density_res.lane_densities,
                interval_start=now
                - timedelta(seconds=max(1, int(job.video.duration_seconds or 10))),
                interval_end=now,
            )

            # Congestion Detection
            cong_thresholds = get_setting_value("congestion.thresholds")
            cong_detector = CongestionDetector(thresholds=cong_thresholds)
            cong_eval = cong_detector.evaluate(
                density_score=density_res.density_score,
                vehicle_accumulation=effective_count,
                avg_speed_kmh=None,
            )
            CongestionEvent.objects.create(
                camera=job.camera,
                road_segment=job.camera.road_segment,
                severity=cong_eval.severity,
                density_score=density_res.density_score,
                vehicle_accumulation=effective_count,
                avg_speed_kmh=cong_eval.avg_speed_kmh,
                speed_measurable=cong_eval.speed_measurable,
                is_active=cong_eval.is_congested,
                started_at=now,
                reason=cong_eval.reason,
            )

            # Short-term ML Prediction
            predictor = TrafficPredictor()
            pred_out = predictor.predict(
                timestamp=now,
                current_density=density_res.density_score,
                vehicle_count=effective_count,
                horizon_minutes=30,
            )
            pred_model_ver, _ = MLModelVersion.objects.get_or_create(
                name="TrafficIQ-RandomForest",
                version="1.0.0",
                defaults={
                    "model_type": MLModelVersion.TYPE_PREDICTION,
                    "framework": "scikit-learn",
                },
            )
            TrafficPrediction.objects.create(
                camera=job.camera,
                road_segment=job.camera.road_segment,
                model_version=pred_model_ver,
                horizon_minutes=30,
                target_timestamp=now + timedelta(minutes=30),
                predicted_density=pred_out.predicted_density,
                congestion_probability=pred_out.congestion_probability,
                expected_condition=pred_out.expected_condition,
                confidence_lower=pred_out.confidence_lower,
                confidence_upper=pred_out.confidence_upper,
                features_snapshot=pred_out.features,
            )

            # Signal Optimization Recommendation (requires human approval)
            sig_cfg = SignalConfiguration.objects.filter(camera=job.camera).first()
            if sig_cfg and cong_eval.is_congested:
                optimizer = SignalOptimizer(constraints=get_setting_value("signals.constraints"))
                cur_cfg = {
                    "green_duration_sec": sig_cfg.green_duration_sec,
                    "yellow_duration_sec": sig_cfg.yellow_duration_sec,
                    "red_duration_sec": sig_cfg.red_duration_sec,
                    "cycle_length_sec": sig_cfg.cycle_length_sec,
                    "priority_lane": sig_cfg.priority_lane,
                }
                rec = optimizer.recommend(
                    current_config=cur_cfg,
                    density_score=density_res.density_score,
                    congestion_severity=cong_eval.severity,
                    lane_densities=density_res.lane_densities,
                    predicted_density=pred_out.predicted_density,
                )
                SignalRecommendation.objects.create(
                    signal_config=sig_cfg,
                    current_config=cur_cfg,
                    recommended_config=rec.recommended_config,
                    reason=rec.reason,
                    expected_benefit=rec.expected_benefit,
                    congestion_severity=cong_eval.severity,
                    status=SignalRecommendation.STATUS_PENDING,
                )

            if density_res.density_level in ("high", "critical"):
                Notification.objects.create(
                    target_role_slug="traffic_operator",
                    zone=job.camera.zone,
                    event_type="high_density",
                    severity=Notification.SEVERITY_WARNING
                    if density_res.density_level == "high"
                    else Notification.SEVERITY_CRITICAL,
                    title=f"{density_res.density_level.title()} Traffic Density at {job.camera.camera_code}",
                    message=f"Detected {effective_count} vehicles (density score {density_res.density_score:.1f}).",
                )

        job.status = VideoProcessingJob.STATUS_COMPLETED
        job.progress_pct = 100.0
        job.frames_processed = frames_processed
        job.vehicles_detected_count = len(detection_objs)
        job.unique_tracks_count = unique_vehicle_count
        job.completed_at = timezone.now()
        job.processing_logs = [
            *job.processing_logs,
            f"[{timezone.now().isoformat()}] Completed: {frames_processed} frames, {len(detection_objs)} detections, {unique_vehicle_count} unique tracks.",
        ]
        job.save()

        broadcast_traffic_event(
            "job_completed",
            {
                "job_id": str(job.id),
                "status": "completed",
                "progress_pct": 100.0,
                "vehicles_detected_count": len(detection_objs),
                "unique_tracks_count": unique_vehicle_count,
            },
        )
        return {"job_id": str(job.id), "status": "completed", "unique_tracks": unique_vehicle_count}

    except Exception as exc:
        logger.exception("Video processing job %s failed: %s", job_id, exc)
        job.status = VideoProcessingJob.STATUS_FAILED
        job.error_message = str(exc)
        job.completed_at = timezone.now()
        job.processing_logs = [
            *job.processing_logs,
            f"[{timezone.now().isoformat()}] Failed: {exc}",
        ]
        job.save()
        broadcast_traffic_event(
            "job_failed", {"job_id": str(job.id), "status": "failed", "error": str(exc)}
        )
        raise
