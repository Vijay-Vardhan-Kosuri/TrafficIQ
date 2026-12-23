"""Test triggering video processing runs full CV pipeline and completes."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_trigger_video_processing_completes(operator_client, camera, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        uploaded = SimpleUploadedFile("clip.avi", fh.read(), content_type="video/x-msvideo")
    up_resp = operator_client.post(
        "/api/videos/",
        {"title": "Pipeline Clip", "camera": str(camera.id), "file": uploaded},
        format="multipart",
    )
    vid_id = up_resp.data["id"]

    proc_resp = operator_client.post(
        f"/api/videos/{vid_id}/process/",
        {"frame_sample_rate": 2, "confidence_threshold": 0.45},
        format="json",
    )
    assert proc_resp.status_code == 202
    assert proc_resp.data["status"] == "completed"
    assert proc_resp.data["progress_pct"] == 100.0
    assert proc_resp.data["frames_processed"] > 0
