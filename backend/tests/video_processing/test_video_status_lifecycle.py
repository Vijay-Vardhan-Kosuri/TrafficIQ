"""Test video status endpoint returns not_started before processing and completed after."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_video_status_endpoint_lifecycle(operator_client, camera, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        uploaded = SimpleUploadedFile("status_clip.avi", fh.read(), content_type="video/x-msvideo")
    up_resp = operator_client.post("/api/videos/", {"title": "Status Clip", "camera": str(camera.id), "file": uploaded}, format="multipart")
    vid_id = up_resp.data["id"]

    pre_status = operator_client.get(f"/api/videos/{vid_id}/status/")
    assert pre_status.status_code == 200
    assert pre_status.data["status"] == "not_started"

    operator_client.post(f"/api/videos/{vid_id}/process/", {}, format="json")
    post_status = operator_client.get(f"/api/videos/{vid_id}/status/")
    assert post_status.status_code == 200
    assert post_status.data["status"] == "completed"
