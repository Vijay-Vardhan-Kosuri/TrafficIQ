"""Test oversized video upload validation."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings


@pytest.mark.django_db
@override_settings(MAX_VIDEO_UPLOAD_MB=0)
def test_oversized_video_rejected(operator_client, camera):
    big = SimpleUploadedFile("big.mp4", b"0" * 1024, content_type="video/mp4")
    resp = operator_client.post(
        "/api/videos/",
        {"title": "Too Big", "camera": str(camera.id), "file": big},
        format="multipart",
    )
    assert resp.status_code == 400
