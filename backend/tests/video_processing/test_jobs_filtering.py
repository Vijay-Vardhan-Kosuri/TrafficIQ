"""Test video processing jobs list and filtering by status."""
import pytest
from apps.video_processing.models import VideoProcessingJob


@pytest.mark.django_db
def test_processing_jobs_filter_by_status(operator_client, operator_user, camera):
    VideoProcessingJob.objects.create(camera=camera, created_by=operator_user, status=VideoProcessingJob.STATUS_COMPLETED)
    VideoProcessingJob.objects.create(camera=camera, created_by=operator_user, status=VideoProcessingJob.STATUS_FAILED)
    resp = operator_client.get("/api/processing-jobs/?status=completed")
    assert resp.status_code == 200
    assert resp.data["count"] == 1
