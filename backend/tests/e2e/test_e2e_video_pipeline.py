"""End-to-end test: Upload video -> CV detection -> Density -> Congestion -> Prediction -> Signal Recommendation."""
import pytest
from apps.congestion.models import CongestionEvent
from apps.prediction.models import TrafficPrediction
from apps.traffic_density.models import TrafficDensityRecord
from apps.vehicle_detection.models import VehicleDetection, VehicleTrack
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_e2e_video_to_traffic_intelligence_pipeline(operator_client, camera, signal_config, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        up = operator_client.post(
            "/api/videos/",
            {"title": "E2E Corridor", "camera": str(camera.id), "file": SimpleUploadedFile("e2e.avi", fh.read())},
            format="multipart",
        )
    assert up.status_code == 201
    job = operator_client.post(f"/api/videos/{up.data['id']}/process/", {"frame_sample_rate": 2}, format="json")
    assert job.status_code == 202
    assert job.data["status"] == "completed"

    assert VehicleTrack.objects.filter(camera=camera).exists()
    assert VehicleDetection.objects.filter(camera=camera).exists()
    assert TrafficDensityRecord.objects.filter(camera=camera).exists()
    assert CongestionEvent.objects.filter(camera=camera).exists()
    assert TrafficPrediction.objects.filter(camera=camera).exists()
