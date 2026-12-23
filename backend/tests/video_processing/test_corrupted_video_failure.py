"""Test processing a corrupted/non-video file records failure cleanly."""
import pytest
from apps.video_processing.models import VideoProcessingJob, VideoUpload
from apps.video_processing.tasks import process_video_task
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_corrupted_video_marks_job_failed(operator_user, camera):
    corrupt = SimpleUploadedFile("corrupt.mp4", b"not-a-real-video", content_type="video/mp4")
    video = VideoUpload.objects.create(
        camera=camera,
        uploaded_by=operator_user,
        title="Corrupt Video",
        file=corrupt,
        original_filename="corrupt.mp4",
        file_size_bytes=16,
    )
    job = VideoProcessingJob.objects.create(video=video, camera=camera, created_by=operator_user)
    with pytest.raises(RuntimeError):
        process_video_task(str(job.id))
    job.refresh_from_db()
    assert job.status == VideoProcessingJob.STATUS_FAILED
    assert job.error_message != ""
