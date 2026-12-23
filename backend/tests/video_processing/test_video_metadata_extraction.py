"""Test video upload metadata extraction (fps, resolution, duration)."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_video_metadata_populated_after_processing(operator_client, camera, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        uploaded = SimpleUploadedFile("meta.avi", fh.read(), content_type="video/x-msvideo")
    up = operator_client.post("/api/videos/", {"title": "Meta", "camera": str(camera.id), "file": uploaded}, format="multipart")
    vid_id = up.data["id"]
    operator_client.post(f"/api/videos/{vid_id}/process/", {}, format="json")

    detail = operator_client.get(f"/api/videos/{vid_id}/")
    assert detail.data["resolution"] == "640x360"
    assert detail.data["frame_count"] == 30
    assert detail.data["fps"] > 0
