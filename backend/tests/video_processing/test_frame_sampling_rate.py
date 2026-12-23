"""Test frame_sample_rate controls number of sampled frames processed."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_frame_sample_rate_affects_frames_processed(operator_client, camera, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        raw = fh.read()
    up1 = operator_client.post("/api/videos/", {"title": "Rate 1", "camera": str(camera.id), "file": SimpleUploadedFile("r1.avi", raw)}, format="multipart")
    up2 = operator_client.post("/api/videos/", {"title": "Rate 5", "camera": str(camera.id), "file": SimpleUploadedFile("r5.avi", raw)}, format="multipart")

    j1 = operator_client.post(f"/api/videos/{up1.data['id']}/process/", {"frame_sample_rate": 1}, format="json").data
    j2 = operator_client.post(f"/api/videos/{up2.data['id']}/process/", {"frame_sample_rate": 5}, format="json").data
    assert j1["frames_processed"] > j2["frames_processed"]
