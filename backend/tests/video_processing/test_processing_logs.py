"""Test processing logs are recorded on VideoProcessingJob."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_processing_logs_recorded(operator_client, camera, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        uploaded = SimpleUploadedFile("logs.avi", fh.read(), content_type="video/x-msvideo")
    up = operator_client.post("/api/videos/", {"title": "Logs", "camera": str(camera.id), "file": uploaded}, format="multipart")
    job = operator_client.post(f"/api/videos/{up.data['id']}/process/", {}, format="json").data
    assert len(job["processing_logs"]) >= 2
    assert any("Completed" in entry for entry in job["processing_logs"])
