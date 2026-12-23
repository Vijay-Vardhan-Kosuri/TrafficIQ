"""Test uploading a valid synthetic AVI traffic video."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_upload_valid_video_succeeds(operator_client, camera, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        uploaded = SimpleUploadedFile("traffic_clip.avi", fh.read(), content_type="video/x-msvideo")
    resp = operator_client.post(
        "/api/videos/",
        {"title": "Morning Clip", "camera": str(camera.id), "file": uploaded},
        format="multipart",
    )
    assert resp.status_code == 201
    assert resp.data["original_filename"] == "traffic_clip.avi"
    assert resp.data["file_size_bytes"] > 0
