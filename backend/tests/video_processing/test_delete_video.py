"""Test deleting a VideoUpload soft-deletes the record."""
import pytest
from apps.video_processing.models import VideoUpload
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_delete_video_soft_deletes(operator_client, camera, synthetic_video_path):
    with open(synthetic_video_path, "rb") as fh:
        uploaded = SimpleUploadedFile("del.avi", fh.read(), content_type="video/x-msvideo")
    up = operator_client.post("/api/videos/", {"title": "Del", "camera": str(camera.id), "file": uploaded}, format="multipart")
    vid_id = up.data["id"]
    del_resp = operator_client.delete(f"/api/videos/{vid_id}/")
    assert del_resp.status_code == 204
    assert not VideoUpload.objects.filter(id=vid_id).exists()
    assert VideoUpload.all_objects.filter(id=vid_id, is_deleted=True).exists()
