# TrafficIQ System Architecture

## Processing Pipeline

1. **Video Ingestion**: Authorized operators upload video footage (`.mp4`, `.avi`, `.mov`, `.mkv`, `.webm`) via `POST /api/videos/` or configure RTSP/webcam feeds.
2. **Asynchronous Job Queue**: `POST /api/videos/{id}/process/` creates a `VideoProcessingJob` and dispatches `process_video_task` via Celery.
3. **Computer Vision Detection & Tracking**:
   - `ai_engine.detection.VehicleDetector` extracts frames at `frame_sample_rate` and detects `car`, `motorcycle`, `bus`, `truck`, `bicycle`, and `other`.
   - `ai_engine.tracking.CentroidIOUTracker` associates detections across consecutive frames so each vehicle receives one persistent `VehicleTrack`, preventing duplicate counting.
4. **Traffic Intelligence**:
   - `TrafficDensityEstimator` computes `density_score` (0–100) and lane-wise breakdown using configurable `density.thresholds`.
   - `CongestionDetector` evaluates `normal`, `slow`, `heavy`, or `severe` congestion without fabricating speed when uncalibrated (`speed_measurable=False`).
5. **ML Prediction & Signal Optimization**:
   - `TrafficPredictor` (Scikit-learn `RandomForestRegressor`) forecasts 15/30/60-minute density with 90% confidence intervals.
   - `SignalOptimizer` generates constraint-bounded timing recommendations (`requires_human_approval=True`) and supports non-actuating simulation.
6. **Real-Time Broadcast**: Django Channels pushes `job_progress`, `job_completed`, and `job_failed` events over `/ws/traffic/`.
