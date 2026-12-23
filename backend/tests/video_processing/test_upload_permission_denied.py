"""Test auditor cannot upload or process videos."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_auditor_cannot_upload_video(auditor_client, camera):
    f = SimpleUploadedFile("clip.mp4", b"data", content_type="video/mp4")
    resp = auditor_client.post("/api/videos/", {"title": "Denied", "camera": str(camera.id), "file": f}, format="multipart")
    assert resp.status_code == 403
