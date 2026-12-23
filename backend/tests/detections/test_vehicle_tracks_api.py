"""Test vehicle tracks API endpoint."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_vehicle_tracks_api(operator_client, camera, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        up = operator_client.post(
            "/api/videos/",
            {"title": "Tracks Test", "camera": str(camera.id), "file": SimpleUploadedFile("t.avi", fh.read())},
            format="multipart",
        )
    operator_client.post(f"/api/videos/{up.data['id']}/process/", {"frame_sample_rate": 2}, format="json")
    resp = operator_client.get("/api/tracks/")
    assert resp.status_code == 200
    assert resp.data["count"] > 0
