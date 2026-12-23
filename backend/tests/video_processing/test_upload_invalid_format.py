"""Test unsupported file formats are rejected on video upload."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_upload_unsupported_extension_rejected(operator_client, camera):
    bad_file = SimpleUploadedFile("malware.exe", b"MZ...", content_type="application/octet-stream")
    resp = operator_client.post(
        "/api/videos/",
        {"title": "Bad Upload", "camera": str(camera.id), "file": bad_file},
        format="multipart",
    )
    assert resp.status_code == 400
