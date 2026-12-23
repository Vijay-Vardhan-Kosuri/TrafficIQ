"""Test detection statistics endpoint matches persisted tracks."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_detection_statistics_endpoint(operator_client, camera, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        up = operator_client.post(
            "/api/videos/",
            {"title": "Stats Test", "camera": str(camera.id), "file": SimpleUploadedFile("s.avi", fh.read())},
            format="multipart",
        )
    job = operator_client.post(f"/api/videos/{up.data['id']}/process/", {"frame_sample_rate": 2}, format="json").data
    stats = operator_client.get(f"/api/detections/statistics/?camera={camera.id}").data
    assert stats["unique_tracked_vehicles"] == job["unique_tracks_count"]
    assert stats["total_frame_detections"] == job["vehicles_detected_count"]
